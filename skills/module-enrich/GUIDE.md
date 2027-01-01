---
name: module-enrich
description: >-
  Resolve rsIDs to coordinates, mint allele ids, and read the one report that can catch a mistake no
  offline gate can. Covers the resolver chain and what `--offline` really costs, the off-by-one
  signature and why the count is a floor, why unreachable is not absent, recovering an rsID from an
  old-assembly coordinate, what a filled coordinate changes downstream, and the edits that corrupt a
  minted id.
  Triggers: "enrich", "resolve coordinates", "resolution.csv", "ref mismatch", "unresolved rsID",
  "GRCh37 coordinate", "hint recover", "VRS", "not_found", "unreachable", "vrs_id", "expanded to N
  rows", "pseudoautosomal".
---

# Stage 4 — enrich

**Lifecycle stage:** 4. The first of the two stages that fetch, and **the only tier that may hold a
reference sequence** — so the only place these checks can live at all.

This stage turns what the author wrote into something a VCF can join, and reports every disagreement
between the module and the genome. **Curate before you enrich**: a drafted row leaves `<<REPLACE>>`
where a human must decide, and that placeholder makes every loader refuse the file — `enrich_module`
included, deliberately, because forward resolution is allele-aware and a placeholder genotype would skip
the allele filter on exactly the one-to-many rsIDs that need it.

**A module for another species** (`species` other than 9606): the fact, GWAS, clinical and impact
passes cover humans only, so each answers that it did nothing and that this step is skipped; do not
retry a declined pass. `enrich_literature_pass` runs. **`enrich_module` places the rsIDs through
Ensembl's own species** (enricher 0.14, RM683), locally or with `remote_derive(live=true)`, but only
when Ensembl serves the species on the module's own build. On an older build, offline (the snapshot
lane is human) or with Ensembl unreachable it writes nothing, so read whether `resolution.csv` gained
rows rather than trusting a green run. The compiler applies `resolution.csv` on GRCh38 only, so copy
each placed row's `chrom`, `start`, `ref` and `alts` into `variants.csv`, logged through
`record_override` (one record for the set is enough; say in `reason` how it was derived). That is not
the source checking itself: off GRCh38 the `variants.csv` position is the only one the compiler reads,
and since 0.15 (RM700) a species placement withholds a substitution whose `ref` disagrees with the
assembly (or could not be read), which then stays unplaced and `strict` refuses. **Since 0.16 the
reason is in the answer** (RM731): `enrich_module` returns `withheld_rsids` and
`partially_withheld_rsids`, each keyed by upstream's reason — `ref_mismatch` means the assembly and
Ensembl disagree about the base, `ref_unreadable` only that the base could not be read, so a re-run may
yet place it, and `other_assembly` that Ensembl maps the rsID on another build and nowhere on this one
(so it is never among the partial ones, RM786). **Read `partially_withheld_rsids` even on a fully resolved run**: those rsIDs got a row
from another placement and so are *not* in `unresolved`. Evidence stays the author's.

- **Re-check an animal module's placements after 0.16** (RM745). Multi-base substitutions are tested
  now, so run `refresh_sidecar(sidecar="resolution")` over a module placed by an earlier release. A
  failed or incomplete reference read gives **no verdict at all** rather than a negative one, and a
  resolved rsID is not the end of it: another locus of the same rsID may have been withheld, which is
  what the two dictionaries above are for. A refuted locus is dropped only beside a surviving one: a row
  whose **only** locus was refuted stays in `resolution.csv` and its rsID is named in `withheld_rsids`.
  Delete that row by hand, log it with `record_override`, and enrich again.

- **State `species` before the first enrich.** From 0.15 an animal `genome_build` with no `species:` is
  refused by every human-only pass and by `enrich_module`, before anything is asked (`species_unstated`,
  the line named; SYMPTOMS). Before 0.15 those passes wrote human rows, and adding `species` later leaves
  them in place: even a strict compile can publish a human gnomAD row from `gene_metrics.csv` in a dog
  module. So on a module that once looked human, delete the derived files human runs wrote, the passes
  you never reran included, through `refresh_sidecar` (it captures first; keep `resolution.csv`'s manual
  and animal placements), then rerun the checks that apply and `close_module` again if it was closed. A
  species refusal may list those sidecars with row counts.
- **A `resolution.csv` holding another build's answers is asked again** (0.15, RM699): the species pass
  re-asks Ensembl for a recorded row whose build is not the module's, no `--rederive` needed. Offline, or
  after a decline, the old row stays, the rsID stays unresolved, and `strict` refuses the gap.

## Running it

```
enrich_module(spec_dir="spec")                  # → resolution.csv: rsid ↔ coordinate, VRS ids, ref check
enrich_module(spec_dir="spec", strict=True)
enrich_module(spec_dir="spec", offline=True)    # caches only, zero egress — the ref check runs only with sequence_uri
```

It blocks, and there is no task id and nothing to poll — the tool is declared task-capable, but a client that sends no task metadata gets a plain synchronous call, and the usual ones do not send it. Progress is reported before the work and after, never during, so what you hit on a large module is a client idle timeout. Nothing is written until the end, so an interrupted run persists nothing; and the interruption is client-side only, so the work continues here and still writes when it finishes. After a timeout, count `resolution.csv` against the authored subject count before trusting anything downstream. Several links run in order —
**Ensembl cache → ClinVar snapshot → live Ensembl → gnomAD** — and three checks fold in: the reference
base, `clin_sig`, and rsID currency. Snapshots are provisioned from HuggingFace when absent.

**Offline, an rsID the Ensembl snapshot lacks is asked of the `dbsnp_history` lane** (enricher 0.11, RM501):
dbSNP's merged and unsupported ids, so a merge is placed under its current id and a retired one recorded
`withdrawn`. Without the lane those rsIDs stay unplaced and a strict compile refuses naming the history
snapshot. Get it with `provision_caches(lanes=["dbsnp_history"])`; it is read where
`JUST_DNA_DBSNP_HISTORY_CACHE` points, else under the cache base. Online the live sources answer first, and the
lane judges an id dbSNP serves with no placement (0.12, RM515).

**`offline=True` is not a cheaper version of the same run.** It restricts to local caches, and the
reference check — the only thing that can catch a shifted coordinate — **does not run** unless
`sequence_uri` names a host FASTA whose contigs match GRCh38. Read `ref_not_checked` and `ref_checked`:
an empty `ref_mismatches` with `ref_not_checked` set means *unchecked*, never *clean*. A FASTA can bind
some contigs and not others (Ensembl's primary assembly fails GRCh38's digest on several);
`warnings` names the contigs it did not read, and the VRS coverage line names the alleles left without an id.
**Online, a contig the FASTA does not bind is read from the remote reference** (enricher 0.12, RM504), so a
partial FASTA costs an online run nothing; offline those contigs get no bases. Online, `sequence_uri` may
instead name another seqrepo service than the default one: the registry serves GRCh38 at
`seqrepo+https://module-registry.just-dna.life/api/v1/seqrepo` (the polygon at `module-polygon.just-dna.life`).
The tool asks it for chromosome 1 before the run and refuses a URL that does not answer; offline it refuses.

A networked run answers some subjects from the host's stored live answers, and `answer_usage` says how many per
source. To ask every source afresh (a stored answer you suspect is stale, a release you want read now), pass
`answer_store=false`; its lines then read `Live lookups (answer store off)`. `JUST_DNA_ANSWER_STORE` set empty
in the server's environment (or a `.env` it reads at start) does the same for every tool.

### If this machine has no snapshots: `remote_derive`

`enrich_module` reads snapshot lanes, and **the Ensembl one is about 14 GB**. Without it nothing
here can place an rsID — so on a machine that does not hold it the route is to have a registry
enrich the spec and hand the tree back:

```
registry_caches(target="test")                         # which lanes are here, which are there
registry_lane_lookup(lane="mane", target="test")       # one lane's tables; add table= and keys= for rows
remote_derive(spec_dir="spec", namespace="you", name="mod")   # dry run: what installing would displace
remote_derive(spec_dir="spec", namespace="you", name="mod", dry_run=False)
```

**Read the dry run before the write, and read `decisions` first.** It uploads your spec — the
server merges rather than clobbering, so a hand-curated `source="manual"` row normally travels up
and comes back — and `decisions` is every row your files carry that the returned tree does not. Those
are **not applied**: a missing row is either the source withdrawing an answer or the remote run being
unable to ask, and only you can tell those apart. The previous bytes are captured and the capture is
read back and hashed before anything is replaced. A table you already carry under its **deprecated
spelling** is written to that file rather than beside it, so this never leaves you two copies of one
table; a spec already carrying both is refused before anything is written.

**Read `not_produced` too, and read it as a question.** It lists every derived table the run did not
produce, and an entry means *"not produced here"* rather than *"your module has none"* — a pass gated
on a credential that deployment does not hold writes nothing and records no reason at all.
`registry_caches` answers the snapshot half of that and nothing answers the credential half, so this
is one to put in front of a person. **`null` there is not an empty list**: it means the archive
carried no report, so the question could not be put.

**By default it runs what a publish runs, which is less than a check.** No frequency, literature,
identifier, ACMG or PGx pass — those are egress spent on a verdict, and this call is for the bytes.
Since registry 0.30, `passes=[...]` asks for the others by their command names (`gwas`,
`frequencies`, `alphagenome expression`, …), from the server's snapshots unless `live=true`, and
`passes_report` says what each did. So
`enrich_facts`, `enrich_literature_pass`, `enrich_gwas_effects` and
`enrich_expression_effects` run here by default, and on the server only when asked by name. A
lane the deployment lacks comes back naming that lane, which is different from the tier being
absent and only one of the two is fixed by provisioning.

**Named studies' full results, null ones included: `enrich_gwas_summary_stats`.** After
`enrich_module` has written GRCh38 placements, give it GWAS Catalog accessions (`studies=["GCST…"]`)
and it writes each study's harmonised test of each module variant to `gwas_summary_stats.csv`, a
non-significant result included, matched by position and allele pair. A variant the study lacks is
listed in `not_in_study` and means untested, never no effect; a study that could not be read is
`unread`, unchecked. Cost follows the studies' files (range reads, or a whole-file stream under
`max_stream_mb`). The `gwas_summary_stats` dossier in `module-tables` says what each cell is; none of
it is a `weight`.

**Substitution VRS ids mint offline; indels and MNVs need the reference sequence.** Expect ~50% id
coverage on an indel-heavy module offline against ~99% online. Re-run `vrs mint` **without** `--offline`
to fill the rest.
An offline run with `enrich_module(sequence_uri=…)`, an indexed GRCh38 FASTA on this host
(`just-dna-enricher fasta index` writes the `.fai`), reads bases locally and left-aligns indels too,
but only on contigs whose bases match GRCh38 (a primary assembly from another provider may fail several):
every other contig is named as not read, never guessed.

## What else the enrich pass checks, and the tables beside it

- **HLA allele names** (0.10, RM350; 0.11 widened it): `enrich_module` checks the HLA names in
  `allele_function.csv`, `haplotypes.csv` and `diplotypes.csv` against a pinned IPD-IMGT/HLA release and records
  `hla_allele_assignment`. The list is the per-host `ipd_imgt_hla` lane, which the curators ask never be
  mirrored: `provision_caches(lanes=["ipd_imgt_hla"])` builds it here. With no list the check records itself
  skipped, never passed. `SYMPTOMS.md` decodes its two warnings.
- **Fact tables this pass does not write** are filled the first time, and re-derived later, by
  `refresh_sidecar`: `gene_validity.csv` (ClinGen's gene-disease validity and STRchive's repeat grades, one call),
  `clinical_assertions.csv` (ClinVar's per-allele review status), the Open Targets tables and `ld_pairs.csv`.
  [`module-refresh`](../module-refresh/GUIDE.md) says what each costs.

## AlphaGenome, and the one thing it does not tell you

`enrich_expression_effects` fills `expression_effects.csv` — one row per `(variant, gene)` saying which
way a variant moves that gene's predicted expression and how many tissue tracks agree. Then
`top_expression_effects` reads it back strongest-first, because the pass answers for **every scored
variant in the window** and a 4 kb query returns ~12,000 rows.

That is a prediction. For a measured answer on one allele, `lookup_eqtl` reads GTEx v8's eQTLs from
this machine's `gtex_eqtl` lane (`provision_caches(lanes=["gtex_eqtl"])` builds it), or, without one, the
registry's copy (registry 0.45's `hint_eqtl`; its `route` says which answered). It answers in three
states: `significant`, `tested_null` (GTEx tested the allele and found nothing), and `untested` (GTEx
never asked, which is no evidence either way). Every slope is on `effect_allele`, GTEx's ALT, so read it
against the allele your row carries. GTEx's terms for commercial use are unknown: record that on the
source's licensing row if a row cites it.

**Two things decide whether you should run it at all.**

**It is sized by the interval, not by your module.** A whole gene plus its attribution flanks is ~3.1M
SNVs and about 47 minutes. Pass `chrom`/`start`/`end` and query a window around what you care about;
`gene` stays required either way, because the server-side filter is a requirement rather than an
optimisation. The cost prints before the query runs.

**It makes the module non-commercial, with no way to opt out.** AlphaGenome **Atlas** output is
non-commercial-only. The pass writes `alphagenome_atlas` into `licensing.csv` with
`commercial_use=false`, and the most restrictive term binds the whole artifact — so `validate_module`
will report your `license:` disagreeing with it and decline to adjudicate, which is correct. Say which
you meant in `README.md`. **`alphagenome_atlas` and `alphagenome_avi` are two sources with two licence
classes**; reading "AlphaGenome is permissive" off the AVI row and joining a table this pass wrote
mis-licenses the module.

### The step this pass cannot take for you

`effect_direction` is an **expression** direction. Upstream's own field documentation says it is not a
clinical one: *raising a gene may be good, bad or neither.* So going from `decrease` to
`state=protective` on a `variants.csv` row is **your judgement**, not a derivation — the kind of cell
§2 says only a pilot settles.

If you take that step, take it visibly:

- say in the row's `conclusion` that the basis is a prediction and no study grounds it,
- set `method` to name the prediction and `stat_significance` to `unknown`,
- log it with `record_override`,
- and leave the row without a `studies.csv` entry rather than inventing one.

`audit_module`'s `directional_claims_without_studies` will list those rows whether or not you did any
of that. It is not accusing you of anything — an uncited direction is a legitimate thing to publish —
but it is a decision to state rather than a default to inherit.

**A large predicted effect is a reason to read a variant, not a role to assign it.** And `rsid` coming
back null is the ordinary case, because the Atlas answers by coordinate: check `lookup_variant` before
calling anything novel.

## The one mistake nothing offline can catch

**`ref mismatch: N row(s) — coordinate shifted 1 base to the right: `start` is the 1-based VCF position
and must not be converted.`**

Read that line as being about **`start`**, not about `ref`. Your `ref` cells are right; your `start`
cells are each one too low, which is exactly what subtracting one from a VCF position produces. The
field that names it is `RefMismatch.shift`.

**Unless `build_diagnoses` says otherwise.** The same report asks GRCh37 about the mismatched rows (only
those, and a bounded number of them) and lists the ones that read as hg19 coordinates in a GRCh38
module. When a row is in both, the build reading wins: a neighbouring base equal to your `ref` is a
one-in-four coincidence. The fix is then the rs-number `lookup_old_assembly` gives, not a shifted
`start`. An empty `build_diagnoses` means asked and nothing found only when `build_not_diagnosed` is
null.

**Why this report matters more than any other in the toolchain:** a uniformly shifted module passes
`validate`, passes `compile --strict`, reports `fully_resolved: true`, and mints `ga4gh:VA.…` ids the
compiler then reports **verified**. It has happened at scale — **3,038 rows across four modules**, every
one of which cleared every offline gate. [`module-curate`](../module-curate/GUIDE.md) has the authoring-side rule and the one-call
check that catches it on row 1 instead of row 3,000.

**The count is a floor, not a total.** The check can only see rows where the neighbouring base differs
from your `ref` — roughly three in four. And **every id minted for a shifted row names the wrong place
and must be regenerated, not patched**: fix every `start`, delete `resolution.csv`, re-enrich.

Two neighbouring messages, different meanings:

- *"single-base ref disagrees at a position nothing else contradicts"* — the residue. Either the `ref`
  cell really is wrong, or it is a shifted row whose neighbours happen to carry the same base. If the
  run also reported a shift group, assume these belong to it.
- *"multi-base ref disagrees, so the allele spans the wrong bases"* — the corrupting case, and the
  reason `ref` is checked at all: a multi-base `ref` **sets the interval**, so a wrong one mints a
  well-formed id for an allele you did not mean.

All three are **reported, never repaired** — upstream preserves the authored value so the evidence of
the disagreement survives, and that report is theirs, carried across this boundary field for field.

## Unreachable is not absent

**A failed request writes no row.** It lands in `unreachable_rsids`, and **that list is the only thing
worth re-running.** A row that is genuinely `not_found` is a real negative; a row that is missing because
Ensembl 500'd is a question nobody asked.

**Deleting a variant because `enrich` missed it while `lookup_variant` resolves it is the wrong repair**
— it cost a real module `rs6265`. Re-run the unreachable list before touching a row.

The same distinction runs through the downstream passes: `not_found` (the source has no record) is not
`not_covered` (the source cannot cover that locus at all — the Y PAR), and neither is a failure.

## What a filled coordinate changes

- **`resolution.csv` is the pin.** Once it and `literature.csv` exist, every later compile is offline
  and reproducible.
- **It reaches three positional tables as well as `variants.csv`** — `pharm_variants.csv`,
  `haplotypes.csv`, `heteroplasmy.csv` — in `validate` **and** `compile`. The set is
  derived, not listed: every table kind whose model carries both `chrom` and `start`.
- **`diplotypes.csv` and `pgs.csv` are not filled**, for a different reason with a different remedy:
  those models have **no coordinate columns at all**, so a consumer joins them on `rsid` + `genotype`.
- **A `pgs.csv` row with a `model` binds a PGS Catalog score, and enrich then fetches its scoring
  file** into `catalog_score_terms.csv` when the module holds none for its build. The fetch writes the
  score's licence row with your `use` (asked whenever a score is bound, online; `unstated` is a position
  too). `catalog_scores` reports each score: `verified` means the terms read hash to your
  `scoring_digest`, so they are unchanged since you pinned them, not that they are right;
  `unverifiable` means not checked. Review the terms before you pin their digest.
- **One rsID may resolve to several loci.** *"maps to N loci; expanded to N rows"* is normal for a
  paralogous rsID — expected, not an error, and **do not delete rows to suppress it.**
- **A pseudoautosomal variant is recorded once, on X.** That is the spelling every annotation source
  uses, and a standard GRCh38 analysis set hard-masks the Y PAR. The answer's `par_twins_dropped` names
  each Y twin left out; `enrich_module(keep_par_twin=true)` records both; use it only if your reference is
  unmasked. The message *"maps to 2 loci that are 1 place(s)"* is saying **one
  place spelled twice**.

## Edits that corrupt rather than disagree

**A hand-edited coordinate on a VRS-minted row fails the compile unless `vrs_id` is cleared.** A
`ga4gh:VA.…` for a substitution is computed from the coordinate and the alleles alone, with no reference
and no network, so the recomputation is deterministic: a disagreement can **only** mean the stored id is
wrong. That is an error in **both** modes and there is nothing to decide — clear the cell and re-mint, or
fix whichever of `chrom` / `start` / `ref` / `alts` is wrong.

**Never author both sides of a redundancy check.** Hand-writing `resolution.csv` *and* the coordinates in
`variants.csv` makes the cross-check compare your convention against itself, and it agrees perfectly. If
you inherited a `resolution.csv` you did not generate and want to know whether it is right: **move it
aside and re-enrich; comparing the two is the check**, and no command does it for you.

⚠️ **CHECK — `ResolutionRow.fetched_at` dates a withdrawal, nothing else.** The enricher sets it only
when it records a placed row's rsID as withdrawn; every other row leaves it blank. Do not read it as the
row's freshness, and do not build a staleness signal on it.

⚠️ **CHECK — `--no-resolve` ignores an injected table and still exits zero.** Despite the name it is the
master switch for **all** resolution: the resulting digest is byte-identical to compiling with
`resolution.csv` deleted. The MCP `compile_module` tool cannot reach that branch; the CLI can.
[`module-compile`](../module-compile/GUIDE.md) has the full trap.

## Off GRCh38

**Resolution and VRS minting have one refget table** (upstream **RM15**), so on a non-GRCh38 module no
link runs and **no row is recorded at all** — not even `not_found`, which would claim the source was
asked. Your authored coordinates are transcribed under your own build and the module compiles, keyed by
**build-relative** coordinates that will not join against gnomAD, ClinVar or ClinGen.

So on such a module: **author coordinates rather than rsIDs**, since an rsID is only resolvable against
GRCh38, and say so in the README.

**`lookup_old_assembly`** (the CLI's `just-dna-enricher hint recover`) tells you which rs-number GRCh37
dbSNP records at an hg19 coordinate — the fastest way to lift an old panel honestly, because recovering the **rsID** and letting
resolution place it is not a liftover and cannot shift anything. It reports and never fills.

🚧 **ROADWORKS — a non-GRCh38 module gets zero frequencies and the skip barely surfaces.** Any resolution
row off `FREQUENCY_GENOME_BUILD` is skipped — correctly, because gnomAD v4's variant id carries no
assembly, so a GRCh37 coordinate is a well-formed request that returns *a different variant's* frequency.
But the only trace is one counted log line: there is no `off_build` field on the result, and the compiled
module looks exactly like one gnomAD had nothing for. **Guard:** never read an empty `frequencies.csv` as
"gnomAD has nothing"; lift the module to GRCh38 or say so in the README, because no artifact field
records it.

## Re-running this stage

**An existing sidecar is authoritative and merged, never clobbered** — so a re-run after changing an
authored identity refreshes nothing, silently. The concordance pair is the exception: `enrich_module`
rewrites both tables whole, so never type a row there; a judgement on a contested subject is an
`overrides.csv` row. (The Open Targets and `ld-pairs` tables, which this stage does not write, have
exceptions of their own; `module-refresh` lists all three.) The delete is the operation, and the delete is what costs
you `source="manual"` rows.

**A plain re-run does drop one kind of `resolution.csv` row**: the row of a variant no table names any more.
`enrich_module` names each in `resolution_rows_dropped`. If the variant is set aside for good, that is the right
outcome; if it comes back, the sources resolve it again. **A `source="manual"` row is the exception**: since enricher
0.12.0 (RM569) a re-run keeps it even for a variant no table names, so delete it yourself, through a logged edit, once
its variant is gone for good. Deleting the file is what loses a hand placement.

**[`module-refresh`](../module-refresh/GUIDE.md) owns all of it**: what deleting each sidecar costs, `refresh_sidecar`, and the two
passes that break on a second run (`enrich_gene_metrics`' `UnboundLocalError`, and the gene-metrics
override that duplicates instead of overriding). Load it before re-running anything.

## What needs a pilot, and what you may simply fix

**Apply it and say nothing:** re-running the `unreachable_rsids` list; clearing a `vrs_id` that no longer
recomputes from its own row; recording the X spelling of a pseudoautosomal locus; recovering an rsID with
`lookup_old_assembly` and letting resolution place it. None of these has a judgement in it.

**Surface it, and let a pilot settle it:**

- **Which side is right when the module and the genome disagree.** The report never repairs, and the
  authored value survives so the evidence does.
- **Whether an unresolved row should stay.** Unresolved is a legitimate state; deleting a row to make a
  counter look better is not.
- **Whether to author a coordinate at all.** Prefer the rsID; author the coordinate when the rsID cannot
  say which allele the row is about.
- **Whether a `source="manual"` resolution row is still right** after the sources moved.

## What this stage cannot do

**It cannot tell you a coordinate names the variant you meant** — only that the base at that position is
or is not the one you wrote, on the rows where those differ.

**It cannot lift a coordinate between assemblies.** It recovers the rsID instead, which is the honest
operation.

**It cannot mint an id for an indel offline** without a host FASTA (`sequence_uri`), and it cannot
mint one at all off GRCh38.

**It cannot refresh what is already recorded.** That is [`module-refresh`](../module-refresh/GUIDE.md).

## Symptoms

`../module-101/references/SYMPTOMS.md` maps upstream message text to cause and action. The ones that
land here:

- *"ref mismatch: N row(s) — coordinate shifted 1 base"* — above; read it as being about `start`.
- *"<rsid>: not in the injected Ensembl snapshot"* (and the ClinVar twin) — the local snapshot lacks
  it, **not** a claim that the source does. It is no longer a claim about the position either: the
  trailing *"position remains unset"* was split off in enricher 0.6.6, because the live leg had not run
  yet when the line was written. `lookup_variant` says *"<rsid>: position remains unset"* once, at the
  end, when nothing placed the variant.
- *"cannot host the authored genotype … The event sizes differ"* — a real contradiction, and decidable:
  a different variant sharing the rsID.
- *"could not be decided here … the same size but different content"* — **not** a contradiction; the
  locus is kept and `--strict` still compiles.
- *"Enrichment is GRCh38-bound; the module declares genome_build='GRCh37'"* — expected, and the only
  honest answer.
- `par_twins_dropped` (the CLI's *"pseudoautosomal: kept the X spelling"*) — informational, and reported
  so a half-size table is never a surprise.

## Where to go next

| You need | Load |
|---|---|
| the authoring rule behind the off-by-one | [`module-curate`](../module-curate/GUIDE.md) |
| to re-derive without losing curation | [`module-refresh`](../module-refresh/GUIDE.md) |
| the cross-checks that run after this | [`module-check`](../module-check/GUIDE.md) |
| the resolution table in full | [`module-tables`](../module-tables/GUIDE.md) → `references/resolution.md` |
| what a filled coordinate does to the artifact | [`module-compile`](../module-compile/GUIDE.md) |
