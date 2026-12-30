---
name: module-101
description: >-
  Start here to understand the thing. What a just-dna annotation module is, what this plugin can and
  cannot do, the tool roster and how to confirm it is actually reachable, how the four packages fit
  worked examples to read before writing one. The map, not the route: `create-module` owns where
  to enter the lifecycle and which stage skill runs next, and [`module-tables`](../module-tables/GUIDE.md) owns which table a
  finding belongs in.
  Triggers: "what is a module", "what is just-dna", "what can I do with this", "what does this plugin
  do", "explain modules", "module overview", "getting started", "is this for reading my DNA", "what
  kinds of module", "why does this exist", "what are the four packages", "the tools are missing",
  "I cannot see the mcp tools", "is the plugin loaded", "show me an example module", "which skill do I
  need", "which tool do I use".
---

# just-dna modules — the overview

**This is the map, not the route.** It exists so you know what you are looking at and what is
possible; `create-module` answers *where do I enter and what runs next*, and each stage skill owns its
own procedure. If you find yourself deciding a column value from this file, you have gone one level too
deep — stop and load the stage skill, or ask the tool.

**It has two readers and that is deliberate.** You are one: it orients you before you route. The other
is the person you are working for, through you — the analogies, the what-this-cannot-do list and the
worked examples here are written to be *said out loud* to somebody who has never seen a module, which
is why they are longer than you need for yourself. **Nobody will ask for it by name**, which is why it is not on the menu: the person who needs this
file does not know it exists, and the person who knows it exists has stopped needing it. So *you*
notice — they asked what a word means, or described what they want in their own vocabulary with none
of this one in it — and you load it and answer from it rather than from memory. The plugin is meant to
be driveable by someone who cannot read a genetics paper, and this file is the half of that promise
that is not a tool.

## What a module is

**A module is a rulebook.** *If the DNA says X at spot Y, that means Z, and here is who showed it.*

Concretely: a directory of authored CSVs plus `module_spec.yaml`, compiled into a set of parquet
files with a content-addressed `manifest.json`. It carries **annotation only** — lookup tables
mapping a genotype, a diplotype or a measured quantity to a phenotype. *What it looks like on disk* —
below — has the real trees for all four shapes you will meet one in.

**A module is for one species, on one genome build.** Nothing stated means human on GRCh38; a dog
module says so in `module_spec.yaml` and names the dog's build. The species decides which sources can
help: almost every archive this plugin reads covers humans only.

## What you can do with this plugin

| You want to | This is possible | Owned by |
|---|---|---|
| author a module from a trait and some sources | yes, end to end | `create-module` routes it |
| draft rows from a source that publishes them | ClinVar panels, CPIC star alleles, ClinPGx drug response | [`module-draft`](../module-draft/GUIDE.md) |
| find the papers behind a row, and read them | PubMed, Europe PMC, Crossref, preprints, open-access fulltext | `find-evidence` |
| turn rsIDs into coordinates and mint allele ids | yes, and it catches an off-by-one nothing offline can | [`module-enrich`](../module-enrich/GUIDE.md) |
| check what you asserted against what the sources say | reference base, ClinVar call, PMIDs, identifiers, ACMG SF, gene↔locus | [`module-check`](../module-check/GUIDE.md) |
| record published GWAS effect sizes | yes — **beside** `weight`, never into it | [`module-weights`](../module-weights/GUIDE.md) |
| point at a published polygenic score | yes, as a manifest of PGS Catalog ids | [`module-weights`](../module-weights/GUIDE.md) |
| carry a published prediction model: an additive score's or a multinomial model's equations, e.g. eye colour from six SNPs | yes, as its terms (`model_terms.csv`) and the outcome each equation predicts (`meta.csv`); a consumer evaluates them, nothing here does | [`module-tables`](../module-tables/GUIDE.md) |
| carry a classifier as rules: ranked rules where the first that holds names the outcome, or a count ("two or more of these variants") | yes, as rule rows in `meta.csv`; a consumer evaluates them, nothing here does | [the `meta` dossier](../module-tables/references/meta.md) |
| carry an ancestry reference panel: the sites a detector reads, with each population's counts or a PCA decomposition | yes, as its own lead table with no `variants.csv`; the genome under test never enters the module, and a reader brings it | [`module-tables`](../module-tables/GUIDE.md) |
| cite the background a report section needs: how heritable a trait is, how common the condition is, at what age it appears | yes, as `heritability.csv` and `condition_facts.csv` beside whatever leads the module | [`module-tables`](../module-tables/GUIDE.md) |
| build and verify the artifact | yes, reproducibly and offline once resolved | [`module-compile`](../module-compile/GUIDE.md) |
| rehearse a publish, then publish | polygon first, then the immutable catalog | `module-publish` |
| **revise a module that already exists** | yes — and this is the common case | `module-revise` |
| read back somebody else's published module | yes | [`module-diff`](../module-diff/GUIDE.md) |
| compare two versions row by row | yes, offline, grouped by what changed | [`module-diff`](../module-diff/GUIDE.md) |

**What it cannot do, and will not pretend to.** It never opens a VCF, calls a genotype, or gives
medical advice. It does not lift coordinates between assemblies (it recovers the rsID instead). No
tool fills `weight` — that is the author's model of the finding. It does not compute a polygenic
score. And it cannot tell you whether your annotation is medically *correct*: it can only make what
you claimed legible, attributable and checkable.

**One thing worth knowing about a module you did not just compile: `manifest.stats` is written at
compile time.** It describes the whole module, every authored table — so a PGx, copy-number or
activity-bin module reports the genes its rows name, and `registry_search(gene=…)` returns it. A
version published earlier carries whatever its own compile wrote, and the registry is immutable, so
`genes: []` on an old card is a stale snapshot rather than a module with no genes — recompiling and
publishing again is what moves it. Never repair it with an empty `variants.csv`. [`module-tables`](../module-tables/GUIDE.md) carries the detail.

**`--strict` is not a correctness gate.** It means *reproducible*. The compiler never fetches, so it
holds no reference to check a coordinate against: a module shifted one base passes validate, passes
strict compile, reports `fully_resolved: true`, and mints allele ids the compiler then reports
**verified** — a content-addressed id is a correct digest of whatever it is handed. That is not
hypothetical. Four real modules shipped 3,038 shifted variants through every offline gate because one
docstring said `start` was 0-based; **`start` is always the 1-based VCF position — paste it, never
subtract one.**

## The architecture — four packages, one of which fetches

The dependency arrow points inward: **enricher → compiler → format**, plus the registry beside them.
Most confusion comes from mixing them up.

| Package | Owns | Never |
|---|---|---|
| `just-dna-format` | the schema: models, vocabularies, identity, the hashes, signing | fetches; ships a CLI |
| `just-dna-compiler` | spec → parquet + `manifest.json`; validate, reverse, close, templates, hints | fetches; invents a row |
| `just-dna-enricher` | resolution, VRS ids, the derived sidecars, the drafters, **every cross-check** | decides what a variant *means*; repairs an authored cell |
| `just-dna-registry` | accounts, namespaces, publish, search, download, the module card | authors anything |

Two consequences worth holding on to. **The compiler is inject-only** — it consumes a
`resolution.csv` the enricher produced and will not look a coordinate up for you. And **a check that
needs a reference can only live in the enricher**: the compiler can catch two rows contradicting each
other about a reference base, and only the enricher can catch a row contradicting the genome.

`pip install just-dna-enricher` pulls the compiler and the format tier. Python ≥ 3.13. This plugin
wraps all four as MCP tools; `references/CLI.md` names the few things it deliberately does not wrap.

### Thick client or thin: the enricher needs *snapshots*, and you may not have them

Installing the enricher gets you the code. What it reads is a different matter: the **snapshot
lanes**, several multi-gigabyte, and **the Ensembl one is about 14 GB**. Without that one, nothing
can turn an rsID into a coordinate — which for most of a decade meant the authoring half of this
ecosystem worked only for whoever had already downloaded it.

**So there are two ways to be a usable authoring seat, and the plugin will be either.**

| | Thick | Thin |
|---|---|---|
| The snapshots | on this machine | on a registry that holds them |
| `resolution.csv` | `enrich_module` | `remote_derive` — the registry enriches and hands back the tree |
| A variant lookup | off the local lane | routed to `/hint/*` |
| Drafting | a `draft_from_*` tool per source, uploading nothing | `remote_draft`, the same sources drafted where the snapshot is |
| What it costs you | disk | uploading your spec, to one instance you name |

**It is not a mode you pick; it is decided per lane.** A machine holding Ensembl and nothing else —
the common case, since that is the lane `enrich` cannot work without — answers coordinate questions
locally and routes the rest. `registry_caches` reports which lanes are here and which are there, and
it is the **first thing to run when a tool behaves unexpectedly**. `JMC_SNAPSHOT_ROUTE` sets the
policy and `JMC_OFFLINE` outranks it, because routing out is egress.

**Two limits to say plainly.** A lane *neither* side holds is not routed anywhere — the answer comes
from a live service or reports the question as unasked, and `registry_caches` names those in
`unreachable`. A lane that is held but answers strangely may be damaged on disk: `verify_caches` checks
its files against the lane's manifest or published release, and repairing one is the host's step. And
**anything that uploads your module is never automatic**: reads route themselves,
`remote_derive` and `remote_draft` are tools you call. The thin path needs the registry running
`just-dna-registry` 0.25.0 or later; against an older instance those tools refuse with a sentence
saying so rather than failing vaguely.

## The lifecycle

Origin, scaffold, draft, curate, enrich, cross-check, compile, close, rehearse, publish, install — and
a feedback arrow back into the middle of it. **`create-module` holds the diagram**, the entry points
into it, and the tools each stage calls, along with the two ordering rules that matter more than the
order itself and the fact that only enrich and cross-check ever fetch. Load it when the question is
*what runs next*.

**A second pass is the normal state of a module, and it has six shapes** — prose, review, evidence,
data, source refresh, rebuild. They compose, they differ in what they invalidate, and the version
number is *not* how you tell them apart: **there is no versioning contract.** `2.0.0` does not mean
reviewed, a module may sit at `1.0.0` forever and be fine, and no agent may withhold a publish
waiting for a milestone that does not exist. What accumulates trust is what the module *records* —
`authorship` and its `kind`, the checks in `verification.json`, the closure. Beside the module, the
registry keeps what other people said of it: reviews, and the ones its owner highlighted, which a card
counts as curated (`registry_reviews`). `module-revise` owns all of this.

## What it looks like on disk

**A spec directory is flat**: `module_spec.yaml` plus the CSVs you use plus the sidecars the machine
wrote, all side by side, because the compiler reads authored and derived tables from **one directory**.
A compiled artifact is parquets plus `manifest.json` in an `out/` dir you never edit. A module you
download from the registry is the artifact, optionally plus every input — and under one download flag
the machine-written half is re-homed under `derived/`, which is a *presentation* rather than a place a
file lives.

**[`module-tables`](../module-tables/GUIDE.md) holds all three trees, file by file**, along with what the registry hoists, renames
and refuses on the way in. Load it when you need to know where something goes.

## A bundle somebody hands you — the common starting point

**This is the common starting point, not the rare one.** An author arrives with a zip from an outside
session — CSVs already written, a README already claiming things. Such a bundle typically carries the
deprecated `sources.csv` spelling, no `verification.json`, no closure, and no coordinates you can
trust. Triage it before extending it; do not assume the previous author's convention.

The worked case is upstream in `../just-dna-format/data/output/corrected_modules/`: five externally
authored modules where **every coordinate in four of them was one base too low**, because the author
converted the GWAS Catalog's position to "0-based" against a docstring that has since been fixed. All
four passed validate, passed `compile --strict`, reported `fully_resolved: true`, and minted allele ids
the compiler reported **verified**. What defeated the cross-check as well is worth knowing: each module
shipped its own hand-built `resolution.csv`, so validate-by-redundancy compared one author's
convention against itself and agreed.

Three lessons for a handed bundle, all of them cheap:

- **The fifth module was immune, and the reason is a design choice you can copy.** `muscle_lean_mass`
  authors **rsIDs only** and carries no coordinates, so the whole class could not touch it. Author the
  rsID and let resolution place it.
- **Delete a stale sidecar rather than re-running over it.** The repair was `start + 1`, then *delete
  each `resolution.csv`* and re-enrich — because an existing `resolution.csv` is authoritative and
  merged, so stale rows persist in silence.
- **Fixing coordinates does not make the module reviewed.** That correction left `weight` values
  rank-normalized by the original agent, `direction` unknown on most rows, `conclusion` prose unread,
  and a README asserting allele validation *that had been performed over the shifted coordinates*.
  Say which of those you did and which you did not; a bundle's own README is a claim, not a receipt.

**There are two jobs, and this plugin only does the first: writing the rulebook, and reading a DNA
file against it.** A module never contains a sample, a genotype under test or a measured value. The
consumer brings the measurement at query time. Correct this misconception early and unprompted with a
non-specialist — their working model is usually "point this at my DNA file and tell me about me", and
every later step reads as nonsense against it.

### The framings that landed on a real beginner

Tested in a real session with someone who had never seen a VCF. The conversation changed the moment
"module" became **rulebook** — *"a module is a rulebook, you should've said so!"*

| Say this | It explains |
|---|---|
| **A module is a rulebook.** "If the DNA says X at spot Y, that means Z, and here is who showed it" | what a module *is*. Lead with this one; it does more work than the rest combined |
| **A variant is a street address.** `rs4988235` names one specific spot where people differ | `rsid` |
| **Your genotype is which letters you have at that address** | `genotype` |
| **There are two jobs: writing the rulebook, and reading a DNA file against it. This only writes** | the misconception that wastes the most time |
| **The module is the knowledge; whoever runs it brings the measurement** | why nothing here opens a VCF |
| **Every row is a claim with a receipt.** `conclusion` is the claim, `pmid` is the receipt | why `studies.csv` is required whenever `variants.csv` exists |
| **A blank cell means "we don't know", never "no"** | the three-valued algebra, and why you must not write `false` to tidy a warning |
| **Those two quote columns mean "someone read this paper and found the sentence" — and that someone may be me** | why a quote is verbatim, says who located it, and is never the title |
| **I write it; if you want a specialist to check it, that becomes a later version with their name on it** | who does what, and why they are not being asked to check the genetics |
| **On a dial, a shared endpoint is a boundary; on a counter, it is two bins claiming the same number** | why `measure_tiling` decides whether bins must touch — the measure's kind only sets the default |

**And never let a metaphor decide a column.** "Rulebook" is the right way to *explain* a module and the
wrong basis for choosing a column, a vocabulary member or a table kind. The instant the question is what
a cell may contain, stop explaining and ask `describe_table` / `table_requirements`. A metaphor that
starts answering schema questions has become a second source of truth.

## First: confirm the tools are actually reachable

**There are no tiers. Every tool is on one surface** — there is no `essentials`/`extended` axis, so a
tool you cannot see is never a tool you lack permission for. It is one of three things,
and they need opposite responses:

| what you observe | what it is | what to do |
|---|---|---|
| the tool answers | the server is live | carry on |
| no `mcp__…just-module-creator__…` tool is listed at all | the names may be **deferred** rather than absent | load the schema first, then call — a **subagent** gets them this way (measured 2026-08-30) |
| listed, but the call errors | the plugin is not loaded, or a stale build is answering | reload the plugin; check which version replied |

**One call settles it.** `list_tables` needs no network, no spec directory and no argument, and its
`produced_by` block reports the format and compiler versions the server is actually running — so the
same call proves the server is there *and* which schema it will answer from. If those versions are
older than the installed packages, you are talking to a stale process, and every schema answer you get
is that stale build's.

**The spine you must be able to call** before starting the lifecycle — if any of these is missing, stop
and fix the install rather than working around it:

`list_tables`, `describe_table`, `table_requirements`, `scaffold_module`, `lint_rows`,
`validate_module`, `enrich_module`, `compile_module`, `literature_search`, `record_override`

That is the taught order's own roster, not a second list to maintain: the same names are in
`server.INSTRUCTIONS` and a test fails if one of them stops being registered.

**Not seeing a tool is not the same as the capability not existing**, and getting this backwards has
cost two unattended runs their conclusions — both reported capabilities absent that were merely
unlisted. Three-valued: *present*, *absent*, *not visible from here*. Only the first two are facts
about the product.

## The tools

Prefer these over shelling out: they return structured results, their schema answers are generated from
the live models, and they cannot reach the one compiler flag that silently produces a module no VCF can
match.

| Do this | Tool | Note |
|---|---|---|
| choose a table kind, learn its columns, its requirements | `list_tables`, `describe_table`, `table_requirements` | — |
| the columns of a table a *pass* writes | `describe_machine_table` | — |
| a CSV header or a stub | `get_template` | — |
| create the spec directory | `scaffold_module` | — |
| check rows **before** writing them | `lint_rows` | — |
| pre-flight, then build | `validate_module`, `compile_module` | — |
| find the alleles for a genotype | `lookup_variant` | — |
| **find the papers behind a row** | `literature_search` | — |
| check a PMID/DOI and read the title back | `lookup_citation` | — |
| where may I read this paper, and read it | `lookup_open_access`, `fetch_fulltext` | — |
| draft variants + studies from ClinVar | `draft_from_clinvar` | — |
| resolve coordinates, mint ids, catch a ref mismatch | `enrich_module` | — |
| identifier currency, **and gene↔chromosome agreement**; a trait term by name | `check_identifiers`, `lookup_identifier`, `search_trait_terms` | — |
| declare the authoring finished | `close_module` | — |
| give the module its picture, an image made elsewhere ([`module-logo`](../module-logo/GUIDE.md)) | `place_logo` | — |
| record why an authored value outranks a source, and read the queue back | `record_override`, `review_queue` | — |
| compare two spec directories, at three grains | `compare_modules` | — |
| content signature, artifact integrity | `module_signature`, `verify_artifact` | — |
| the whole generated DSL at once | `authoring_reference` | — |
| see whether a module already exists, and read one | `registry_search`, `registry_get_module` | — |
| what published modules say about a variant, a gene or a PGS score | `registry_claims`, `registry_search(pgs_id=…)` | — |
| **get a published module onto disk, verified** | `registry_download` | — |
| turn a compiled artifact back into a spec | `reverse_module` | — |
| re-derive a sidecar without losing curation | `refresh_sidecar` | one name costs more — see below |
| get an account and a token | `registry_register` | **no token needed — it mints one** |
| draft the PGx tables | `draft_from_cpic`, `draft_from_clinpgx` | a corpus sizes it |
| has this finding been replicated | `paper_citations` | read `total`; `limit` sizes the answer |
| fill the fact sidecars | `enrich_facts`, `enrich_literature_pass`, `enrich_gwas_effects`, `enrich_gwas_summary_stats` | a corpus sizes it |
| refresh `gwas_effects.csv` | `refresh_sidecar` on that name | a corpus sizes it |
| ask whether it would publish, cost-free | `registry_check`, `registry_validate` | gated |
| publish, or rehearse a publish | `authenticate` → `registry_whoami` → `registry_claim_namespace` → `registry_publish` | gated |

**There is one surface: every tool above is there, always.** Nothing has to be switched on. There is
no mode axis — no `JMC_MODE`, no `--mode`, no `extended` tier — because a narrower surface kept teaching
a step it could not run. `registry_register` is ungated for the same family of reason: it is what mints the token,
so gating it would be a cycle.

**What is left of that line is a warning, and it is worth reading.** The rows marked *a corpus sizes
it* run work sized by how much the world has published rather than by what you named: a citation
graph, a whole-source PGx draft, a pass that rewrites every row. `enrich_gwas_effects` is the sharp
end — a request per page of associations for each variant plus one per distinct study they name,
175 studies for rs1800562's 186 associations. Each tool says this in its own description, so read the description before firing one off on
a large module. Nothing refuses; the budget is yours to weigh.

`refresh_sidecar` inherits that split through its argument rather than through the tool: re-deriving
`resolution.csv` costs what your rows cost, while `literature.csv` and `gwas_effects.csv` run the
expensive passes. It warns and proceeds.

**If a tool you expected is not listed, ask `toolbox` before concluding anything.** Some
deployments run *layered* (`JMC_TOOLBOX=layered`): the core authoring loop is listed and the rest
sit in nine named groups — `evidence`, `identifiers`, `pgx`, `passes`, `review`, `integrity`,
`catalog`, `publish`, `closing`. `toolbox()` names every one of them and what it holds;
`toolbox(groups=["evidence"])` reveals that group to your session and it stays. The taught order
above never needs a reveal — everything it names is core.

If `toolbox` says it is not holding that tool, then your install is **older than the tool**, not
narrower: an MCP surface has no *switched off* state, so absence otherwise looks exactly like never
built. Either way, never substitute a shell recipe or a raw HTTP call for a tool you cannot see —
you lose whatever it does beyond fetching, which for `enrich_gwas_effects` is the sidecar it writes
and the licence rows it records on the way.

**Every registry tool takes a `target`.** Writes default to the polygon; **catalog reads have no
default and refuse to guess** — reading the instance you did not just write to is what makes a fresh
publish look like a broken catalog.
`references/CLI.md` names the few things no tool wraps — signing, the PGx cross-checks,
snapshot building.


## For the author: the minimal surface

Almost every module you will meet is **three files plus one**:

| File | What it is | Required? |
|---|---|---|
| `module_spec.yaml` | who the module is, which build, what its weights mean | **yes** — the only always-present file |
| `variants.csv` | one row per (variant, genotype), with the conclusion a reader gets | no, but it is the commonest lead table |
| `studies.csv` | the receipt for each claim | **iff `variants.csv` is present** |
| `README.md` | the prose — **and it becomes the catalog card** | no, but a module without one has a blank card |

That is the whole minimal surface. Everything else is optional and additive: more authored table
kinds for pharmacogenomics, binning, polygenic scores and prediction models, a licensing ledger, and
machine-produced sidecars you read but never hand-finish. `list_tables` names every one of them;
don't carry a count of them in your head, it grows with each release.

**A module includes only the tables it uses — `variants.csv` is not mandatory.** A PGx or binning module
carries no `variants.csv` and therefore no `studies.csv` requirement, which surprises people. **So the
kinds of module you can build are:** a curated variant panel; a gene panel drafted from ClinVar and then
curated; a pharmacogenomics module (star alleles, single-variant drug response, or both); a measurement
module (repeat expansion, copy number, mtDNA heteroplasmy, metabolizer activity, PRS percentile bands); a
pointer module naming published PGS scores; a prediction model carried as its published equations (an
additive score, or class probabilities such as eye and hair colour), with no `variants.csv` at all; an
ancestry reference panel, which is a detector's sites and its populations and annotates no genotype at
all (0.16); or a mix. Any of them can carry cited background for its report sections —
`heritability.csv` and `condition_facts.csv` — but neither of those can be a module on its own.

**Which table a finding belongs in, and every column of every one of them, is [`module-tables`](../module-tables/GUIDE.md).** It
routes to an exhaustive dossier per table. Do not decide a table from this file.

### Read one before you start

Worked modules ship in `../just-dna-format/reference_examples/`, each with a README that says
what it demonstrates and often what it *broke*. Open the one shaped like what you are building.

| If you are building | Read | It is |
|---|---|---|
| a curated variant panel | `hfe_hemochromatosis` | 13 rows, one gene, the whole SNP core done by hand |
| a panel drafted from ClinVar | `pathogenic_clinvar`, `hboc_palb2` | 328 rows drafted then curated; and the one module that exercises every derived producer |
| star alleles | `cyp2c19_star_alleles`, `apoe_epsilon` | the biggest module here (1190 diplotypes, curated by *subtraction*); and haplotypes named `e2`/`e3`/`e4` rather than `*2` |
| single-variant drug response | `pgx_slco1b1_simvastatin` | nine rows for one variant and one drug, and the only module with a pinned licence hash |
| a repeat expansion | `fmr1_cgg_repeat`, `htt_repeat_expansion` | bins with a citation on each; and the same thing left deliberately uncited so the gap stays visible |
| mtDNA heteroplasmy | `mt_heteroplasmy` | tissue in the key, and VCF pointers that must name their namespace |
| structural or copy-number | `cyp2d6_structural`, `mt_common_deletion` | symbolic alleles, and a deletion no VRS id will ever name ; its extent (breakpoint ranges a sample's call is matched against) goes in [`sv_extents.csv`](../module-tables/references/sv_extents.md), 0.15 |
| compound heterozygosity | `hfe_compound_het` | cis and trans as two rows, indistinguishable to a consumer without phase |
| anything on GRCh37 | `grch37_build`, `cyp2c9_warfarin_grch37` | the non-GRCh38 paths, and the hand-injected `source=manual` resolution rows |
| anything near a PAR | `par_boundary`, `shox_par1` | pseudoautosomal as a property of the *locus*, never of the gene |
| a prediction model | `hirisplex`, `metaprs_cad` | three published multinomial models as equations, and no `variants.csv`; a local score bound to a PGS Catalog score |

**Four facts from that corpus that will recalibrate what you think a module needs** (counted on the 24
examples at upstream's `v0.12.1`, 2026-12-21; the corpus grows, so recount before quoting a number).

- **Eleven of the 24 carry no `variants.csv` at all**, and ten of those carry no `studies.csv`
  either. `htt_repeat_expansion` is three files total and holds no coordinate anywhere.
- **`weight` has never been authored.** The column appears in four of the 24 and is blank in all
  42 cells. One module declares `weighting:` and it is a *negative* declaration — *"scale: none — this
  module authors no weights"*, pointing a reader at `gwas_effects.parquet` instead.
- **Two declare a `version:`; one carries `authorship:`.** Neither is required, and their absence says
  nothing bad about a module.
- **All 24 are closed, and six record no check at all.** A closure says *a human declared these
  bytes final*; it does not say anything was verified, and `close` drops check records that no longer
  describe the authored bytes. **A closed module is not a checked module.**

**Never ask an author for what only a reviewer can give.** The person you are working with brings the
theme and the sources — a trait they care about, three PDFs, a podcast. The triage, the rows, the
conclusions and the located passages are yours. An author who cannot read a genetics paper cannot
tell you whether your `state` is right, and asking sends them away to find someone who can — which
is a later pass, performed by a different person.

## For the agent: the surface beyond the author's

Eight tables are written by a **machine**, not by you: `resolution.csv`, `frequencies.csv`,
`gene_metrics.csv`, `literature.csv`, `gene_validity.csv`, `clinical_assertions.csv`,
`gwas_effects.csv` and `verification.json`. You need to know they exist and that they behave unlike
authored ones — they **merge rather than clobber**, they are hashed **by their facts rather than their
bytes**, and re-deriving one means deleting it first, which discards hand-curated rows along with stale
ones. `licensing.csv` is the one of them a human is expected to write.

**[`module-tables`](../module-tables/GUIDE.md) carries the roster, who writes each, and a dossier apiece.** The compiled artifact is
nineteen possible parquets plus `manifest.json`; you never write parquet by hand, and `reverse` is a
fixed point rather than a backup — it cannot restore `authorship`, the verification record or the
closure. **The module in your repository is the source of truth.**

## The rules the tools enforce rather than merely document

*These mirror `server.INSTRUCTIONS` deliberately — if the two ever disagree, the server is right and
this is stale.*

1. **Ask the tool, never memory.** Every column list, vocabulary and requirement is generated from
   the live models, so `describe_table` / `table_requirements` / `authoring_reference` cannot drift
   from what the compiler accepts. No skill here reproduces them.
2. **You may write, and every write is logged.** This is the authoring layer — the business decision
   is delegated here, so filling or correcting a cell is legitimate where the same act inside the
   compiler would not be. Two kinds of cell are still withheld, and neither is a refusal to write on
   principle: **a value a later check compares against that same source** (filling it from there
   makes the check agree with itself, permanently, and moves the row from honestly unverified to
   *apparently* verified), and **a value only a pilot can settle** — a genotype, a weight, a
   conclusion, a direction. Where a lookup reports `applied: false` with a `refusal`, that is
   upstream reporting what *it* did; pass it through untouched and never present your own write as
   theirs.
3. **A mismatch against a source is not a defect report.** Archives lag the edge — a retraction, a
   refuting meta-analysis, a bigger cohort. A row that disagrees with ClinVar may be the module
   being right and current while the archive is stale, so conforming it silently *degrades* the
   module and the check then agrees with itself and reports green. Editing against a source needs a
   reason that outranks the source, and that reason gets written down.
4. **A check that could not run is not a check that passed.** `null` and `unknown` never collapse
   into a pass, a blank cell means *we do not know* and never *no*, and the warnings on a green run
   are the interesting output.

> **Rule 2 was "Report, never repair" until 2026-08-20, and it was the *format* layer's rule.** The
> compiler cannot record who decided a value, so writing one there would launder a machine's guess as
> an author's judgement. Here, that decision is delegated to us. `RM15` is the audit that separated
> the two; `CLAUDE.md` §2 carries the counterstance in full.

## "How do I create one?"

**Load `create-module`.** It asks where the author is actually standing — nothing yet, a theme plus
some sources, a bundle from an outside session, a source that publishes the rows, or a module that
already exists — and routes to the stage that owns that answer. Expect a small module's first pass to
be one working session, and expect a second pass later: that is normal, not a sign the first one was
wrong.

## Where to go next

**Reading the pointers:** `` [`module-tables`](../module-tables/GUIDE.md) → `references/variants.md` `` means *that file, under that
skill's directory* — `skills/module-tables/references/variants.md`. A `references/` path with no skill
in front of it belongs to the skill you are reading. Dossiers are files, not skills: read them on
demand, do not invoke them.

| Step or question | Load |
|---|---|
| **make a module — where to enter, what runs next, what to call** | `create-module` |
| **a spec directory whose state nobody knows** | `module-status` |
| **run it on a genome here, without publishing** | `module-install-local` |
| what a `weight` means | [`module-weights`](../module-weights/GUIDE.md) |
| how a reader joins this to a VCF | [`module-consumer`](../module-consumer/GUIDE.md) |
| which table kind a finding belongs in, and every column of it | [`module-tables`](../module-tables/GUIDE.md) |
| what a module looks like on disk, and what `derived/` is | [`module-tables`](../module-tables/GUIDE.md) → `references/LAYOUT.md` |
| a message you do not recognise | `references/SYMPTOMS.md` |
| the CLI surface, and what is not wrapped | `references/CLI.md` |
| finding, verifying and reading the literature | `find-evidence` |
| **"has this already been decided?"** | `../just-dna-format/docs/FAQ.md` — keyed by *question*, one or two sentences and a link, and **a refusal is an answer**. Most of it is a repair somebody proposed that was checked and rejected for a reason worth knowing. Read it before proposing a fix to the format. |
| the design behind any of it | `../just-dna-format/docs/`: `MODULE_LIFECYCLE.md` (the stages and every later pass), `SCHEMAS.md` (the models), `COMPILER.md` (the transform, and its blind spots), `ENRICHER.md` (the network tier and every check) |

**A message that cites an `RMn` means known and deliberate, not broken.** Leave the data honest, note
the limitation, and do not invent a workaround — `../just-dna-format/docs/RM_TOC.md` says what any
given number is. The two you will actually meet:

- **RM5 — a symbolic allele must carry its length; other structural spellings are outside the
  grammar.** The format accepts a symbolic allele with a length (`<DEL:5>`) since 0.6. 5-HTTLPR, ClinPGx
  `del`/`ins`, CPIC's `x≥3` and `DELTCT` are not in the grammar, so the PGx passes skip such rows and
  count them rather than coercing them. Distinct from IUPAC ambiguity codes (`R`, `Y`, `N`), which record an
  uncertainty that was never expressible and **must never be expanded** into the alleles they could
  stand for.
- **RM15 — multi-build support.** GRCh38 is the only assembly with a refget table, so VRS minting and
  rsID resolution are GRCh38-only. Off GRCh38, expect less and say so in the README.

**No skill carries the whole procedure, and `create-module` is not one either.** The 1431-line version
that did was dismantled on 2026-08-20 and every line of it now sits in the stage that owns it; what came
back under that name on 2026-08-21 is a **router** — the entry points, the stage order and the tools each
stage calls, and nothing a stage skill already owns. **Load the stage you are in**, and load
`create-module` when you do not yet know which stage that is: it names the spine in lifecycle order, the
second-pass three (`module-revise`, [`module-refresh`](../module-refresh/GUIDE.md), [`module-diff`](../module-diff/GUIDE.md)) and the references the stages read.

## What this file deliberately does not contain

No column lists, no vocabularies, no requirement tables — **ask the tool.** No procedure — that is the
stage skills. No route — that is `create-module`, and the lifecycle diagram lives there rather than here. No per-table contracts — that is [`module-tables`](../module-tables/GUIDE.md) and its dossiers. The symptom lookup and
the CLI surface live in `references/` here rather than in the body, because they are read *from* every
stage rather than *by* this one. If a question is answerable only with a specific cell value, a specific
flag or a specific warning phrase, it is a subskill's question and this file should not have grown to
hold it.
