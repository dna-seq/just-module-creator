## Abstract

Genome analysis is an iterative workflow (ask, select data, score, annotate, inspect, and revise), and it is increasingly done inside artificial intelligence (AI) coding assistants rather than in fixed graphical interfaces. But general-purpose language models have been shown to be unreliable when used directly for genomics: to fabricate variant identifiers, misassign effect directions, and attach real PubMed identifiers (PMIDs) to the wrong paper. The Just-DNA ecosystem redirects these assistants from generating disposable code to producing structured, versioned data: *genomic annotation modules* where every variant is linked to its genotype and can carry its evidence, effect size, and a verbatim passage from the source paper. The output is an editable data artifact that a domain expert can review in a spreadsheet without specialized tools.

This paper presents the plugin ecosystem that makes this possible. The authoring plugin, **just-module-creator**, runs inside the AI coding assistants that bioinformaticians and developers already use daily, so module authoring requires no new infrastructure. The underlying toolchain validates authored files against a live schema, checks identifiers against reference databases, and compiles modules into a portable artifact. A shared registry lets independent authors publish, version, and exchange modules—the package-registry pattern applied to genomic annotation knowledge. We also show the plugin as the authoring end of an autonomous research loop: over two weeks, several agent roles re-curated a 164-row longevity module, reading the literature, writing each row with verbatim evidence and rehearsing every version, while a non-blocking, asynchronous human-in-the-loop design confined the maintainer to decisions and irreversible steps. The three scored authoring runs are archived with their inputs and re-score exactly. Against the same model working from the documentation or from example modules, on three papers with two models, no run cited a nonexistent paper; all six of the plugin’s modules passed the format’s strict validation, while eight of the twelve built without it failed validation or placed no variant on the genome. Applying a module to a genome is the work of the annotation consumer, Just-DNA-Lite, the subject of a companion paper . The software is open-source and available at <https://github.com/dna-seq/just-module-creator>.

# Introduction

Genomic annotation connects variant calls to the knowledge that gives them meaning: trait associations, clinical classifications, effect sizes, and the evidence behind each claim. This knowledge is scattered across papers, databases, and preprints, and it changes as new studies appear. Turning it into something a computational pipeline can use requires structured, validated records with unambiguous variant identifiers, genome-build coordinates, and traceable citations.

The wider setting is personal genomics. Genotyping and sequencing now reach individuals directly, and research into how individual variation shapes traits, drug response, and ageing depends on curated knowledge that keeps pace with the literature. Most of that knowledge is assembled by hand, by a few groups, for a few domains. This paper is written for the people who build such resources: bioinformaticians and computational biologists who curate variant knowledge, and developers of artificial intelligence (AI) agents for scientific work. It is not addressed to individuals reading their own genome or to physicians, and nothing it describes is a clinical tool (Appendix <a href="#app:ruo" data-reference-type="ref" data-reference="app:ruo">9</a>).

Researchers increasingly use AI coding assistants such as Claude Code and Codex for this kind of work. When asked to analyze variants, these tools typically generate a script, and the models that write it are known to fabricate identifiers , attach the wrong PubMed identifier (PMID) to a real paper  and cite a source that does not support the claim ; the script itself may reverse an allele or bypass established filters. Each session may produce slightly different code, and the result must be reviewed for correctness, efficiency, and security before it can be trusted. The output is a one-off answer tied to one session, not a reusable resource.

This paper presents the Just-DNA ecosystem, which gives these same assistants a different job. Instead of generating code, the assistant produces structured data: a *module* of editable CSV tables where each variant is linked to its studies, citations, effect sizes, and supporting passages. The input can be anything the assistant can read, from a single sentence describing a trait to a collection of papers or a summary from another model. When the module is enriched, and again when the registry publishes it, every variant’s rsID is resolved against Ensembl’s variation records, which carry dbSNP identifiers. Dedicated checking tools validate gene symbols against the HUGO Gene Nomenclature Committee (HGNC) and trait identifiers against ontology services, compare pharmacogenomic rows with PharmVar, the Clinical Pharmacogenetics Implementation Consortium (CPIC), ClinPGx and regulators’ drug labels, and flag decisions that require domain expertise. Once the module is compiled to machine-readable Parquet files, Just-DNA-Lite joins it to a genome . Modules are versioned and shareable: they can be kept locally, rehearsed in a test registry, or published for others to install and use. The same files can also be written or edited entirely by hand.

This paper makes five contributions:

1.  It describes the module contract shared by manual editors, AI-assisted authoring tools, versioned stores, and the genome-analysis consumer.

2.  It presents `just-module-creator`, an authoring plugin that exposes the public capabilities of the ecosystem’s format, compiler, enricher, and registry packages as typed Model Context Protocol (MCP) tools . The plugin reads the installed schema instead of carrying a copy.

3.  It defines how modules move between a local store, a test registry whose publications can be deleted, and the public catalog while preserving their provenance and the decisions that still require review.

4.  It defines an evaluation protocol for variant recall, citation recall, and effect-direction agreement, compares the workflow with the same model working without the plugin on three papers, and reports catalog statistics from the first eight published modules across three independent namespaces.

5.  It reports a case study of an autonomous curation loop in which agent roles rebuild a longevity module over two weeks, coordinated through version-controlled files and event wake-ups, with human checkpoints that block only the work that depends on them (Section <a href="#sec:loop" data-reference-type="ref" data-reference="sec:loop">5</a>).

# Related work

#### Genome annotation and catalogs.

A variant call records what differs between a sample and a reference genome. Annotation adds information about that call, such as its predicted consequence, known clinical classification, reported trait association, or the conclusion assigned to a particular genotype. The Ensembl Variant Effect Predictor (VEP), ANNOVAR, and OpenCRAVAT/OakVar perform this kind of lookup by joining a callset to established resources . ClinVar and the genome-wide association study (GWAS) Catalog publish records that can supply annotation content . The Human Gene Mutation Database (HGMD) derives variant–disease associations from the literature through manual review , ClinGen provides expert curation within the framework of the American College of Medical Genetics and Genomics and the Association for Molecular Pathology (ACMG/AMP) , and ClinPGx consolidates PharmGKB, CPIC, and PharmCAT into one pharmacogenomic resource . CIViC crowdsources cancer variant interpretation, anchoring every evidence item to a source publication ; its releases are database-wide rather than installable per-topic units, which makes it a source this ecosystem consumes rather than an alternative to it. The Global Alliance for Genomics and Health (GA4GH) Genomic Knowledge Standards define interoperable representations for variant annotations . The problem addressed here begins before the join: selected evidence must be turned into a reviewable, machine-checkable collection that can be distributed and applied consistently.

Table <a href="#tab:comparison" data-reference-type="ref" data-reference="tab:comparison">1</a> narrows the comparison to systems adjacent to the authoring task: annotation engines, extension-based annotation platforms, expert-curated knowledgebases, structured literature extraction, unconstrained model drafting, and `just-module-creator`.

<div id="tab:comparison">

| System | Kind / primary task |  |  |  |  |  |
|:---|:---|:--:|:--:|:--:|:--:|:--:|
| Ensembl VEP / ANNOVAR | annotation engine / consequence prediction against a callset | – | – | – | – |  |
| OpenCRAVAT / OakVar | annotation platform / user-supplied annotation extensions |  |  | – | – |  |
| CIViC | curated knowledgebase / expert-crowdsourced clinical interpretation | – |  |  | – |  |
| PubMind-DB | text-mined database / LLM extraction of variant–disease–pathogenicity records | – |  |  |  |  |
| Raw LLM | general-purpose model / unconstrained drafting | – | – | – |  | – |
| just-module-creator | authoring plugin / create, review, and publish installable modules |  |  |  |  |  |

Qualitative comparison of systems adjacent to annotation authoring. The rows have different primary tasks; the capability columns compare how their structured outputs are created, checked, and shared, as each system documents them. No system was run against another on the same task, so the table says nothing about which produces more accurate records. Runtime annotation speed is outside this comparison and is covered in the companion platform paper .

</div>

<div class="minipage">

*Criteria.* *Versioned modules*: user-installable or distributable annotation units with explicit versions. *Schema validation*: structured records are checked against a declared machine-readable schema. *Provenance tracking*: record- or module-level source links travel with the output. *AI-assisted authoring*: a language model participates directly in creating or revising the structured output. *Shared catalog*: outputs or extensions are discoverable through a shared service. A dash means the capability is not part of the system’s core public workflow, not that no related function can be added around it.

</div>

#### Biomedical text mining and variant extraction.

Conventional named entity recognition systems such as tmVar3 and PubTator3 have improved gene and variant tagging in biomedical text . LitVar 2 searches abstracts, full texts and supplementary data for normalized variant mentions and shows each variant’s dbSNP and ClinVar information . However, as the PubMind authors note, these tools largely stop at tagging entities and do not recover relations such as a variant’s pathogenicity in a particular disease or the experimental evidence behind a classification . PubMind applies instruction-tuned large language models (LLMs) to extract variant–disease–pathogenicity associations directly from over 41 million PubMed abstracts and 5.4 million full-text articles, producing a database of approximately 1.3 million unique variants with contextual annotations . These systems demonstrate that LLM-based literature mining can recover structured variant knowledge at scale, but their output is a flat database rather than a versioned, schema-validated module that an annotation consumer can install and apply to a genome.

#### Factuality and tool use.

Language models can produce fluent text that is unfaithful or nonsensical , including references with fabricated or wrong PubMed identifiers . A benchmark of genomic question answering found confident but wrong answers across models and tasks, among them gene name conversion and single-nucleotide polymorphism (SNP) locations . Tool use reduces the need to improvise when a model can call a typed operation instead . The Model Context Protocol provides a standard for connecting models to external tools . Biomedical MCP services can search literature, ontologies, and variant databases. just-module-creator uses the same general approach, then carries the result into module files that the rest of the Just-DNA pipeline can inspect and reuse.

#### Agent orchestration.

Multi-agent frameworks such as MetaGPT assign distinct roles to several model instances . The plugin described here does not require its own orchestration runtime. Claude Code or Codex supplies the agent, while the plugin supplies the tools and the written workflow. This paper evaluates that authoring path, not a particular choice of language model or agent-team topology.

# Method

## The module artifact

Before it is compiled, a Just-DNA annotation module is an editable directory. It always contains `module_spec.yaml` and at least one recognized table. The table records the thing being annotated, such as a genotype, a diplotype, or a measured quantity. Evidence and machine-written sidecars (tables of records derived from reference sources) are stored separately. Compilation converts this human-readable directory into machine-readable Parquet files and a content-addressed `manifest.json` . The compiled artifact is what a consumer installs and joins to a genome.

The authored files are ordinary YAML, CSV, Markdown, and optional image files. A domain expert can open the tables in a spreadsheet to review and correct an AI draft without special tools. just-module-creator operates on this same directory rather than introducing a separate format for AI-produced content. The module describes how a genotype or measurement should be interpreted if a consumer encounters it. Just-DNA-Lite, or another compatible consumer, supplies the genome or measurement later.

The author does not need to supply this directory, or any CSV file, at the start of a session. Figure <a href="#fig:conversation-to-module" data-reference-type="ref" data-reference="fig:conversation-to-module">1</a> shows how a conversation entry, which can range from a trait name to a collection of papers, moves through routing, scaffolding, and review to a compiled module. The `/create-module` router identifies the appropriate entry point and stage.

<figure id="fig:conversation-to-module" data-latex-placement="ht">

<figcaption>From conversation to a usable module. Module files are intermediate artifacts created by the workflow, not required user inputs. Authored claims remain distinct from derived source records inside the editable workspace.</figcaption>
</figure>

Different claim types (variant associations, study evidence, pharmacogenomic diplotypes, copy-number ranges) belong to separate tables, each with its own schema. The plugin reads column definitions from the installed schema, so an author always sees the version accepted by the current compiler.

## Architecture and lifecycle

Module authoring and sample analysis remain separate until Just-DNA-Lite joins a compiled module to a local genome. On the knowledge path, a person may edit the files directly or use an AI assistant to draft them. Both routes then pass through the same enrichment and compilation steps before the module enters a local or shared store. Figure <a href="#fig:architecture" data-reference-type="ref" data-reference="fig:architecture">2</a> shows the knowledge and sample paths and the boundary between them.

<figure id="fig:architecture" data-latex-placement="ht">

<figcaption>The two paths of the Just-DNA ecosystem.</figcaption>
</figure>

On the sample path (Figure <a href="#fig:architecture" data-reference-type="ref" data-reference="fig:architecture">2</a>), Just-DNA-Lite converts Variant Call Format (VCF) input to Parquet and joins it with compiled modules in a streaming Polars join, producing annotated reports and enriched data that the user can filter. With the ten modules of the companion paper’s October 2026 benchmark, the median time to annotate a whole-genome VCF ranged from 33 to 65 seconds across its three call sets on one workstation. In December 2026, a full run of the current release with all 19 default modules took 216 seconds on a cluster node. The companion paper  describes the sample path and polygenic risk score computation in detail.

Within `just-module-creator` the language model works on the knowledge path: it searches, reads and drafts. VCF filtering, module joins and polygenic scoring remain ordinary software steps with explicit inputs and repeatable code. One optional command crosses to the sample path: when the author asks, `/module-install-local` has the assistant run a module on genomes held by a local Just-DNA-Lite and read which variants each genome carries. The run goes through Just-DNA-Lite’s own server, and the plugin’s code itself still opens no genome. Those per-genome results then reach the assistant’s model provider.

Table <a href="#tab:packages" data-reference-type="ref" data-reference="tab:packages">2</a> lists each component’s responsibility and boundary.

<div id="tab:packages">

| Component | Responsibility | Does not |
|:---|:---|:---|
| `just-module-creator` | research and authoring workflow | process a genome |
| `just-dna-format` | schema and identity rules | access the network |
| `just-dna-compiler` | validate, compile, reverse, and sign | access the network |
| `just-dna-enricher` | resolve, draft, and cross-check | decide scientific meaning |
| `just-dna-registry` | publish, discover, and download modules | author module rows |
| Just-DNA-Lite | filter VCFs, join annotations, and produce reports | define module schema or compiler rules |

Responsibilities across the Just-DNA ecosystem.

</div>

## Determinism, evidence, and responsibility

The compiler establishes structural validity and reproducibility: schema conformance, coordinate resolution, and a deterministic content signature . It does not establish whether the authored claims agree with the literature: a false association in valid syntax compiles without error. Three properties keep the evidence chain auditable.

First, authored values and their checks are kept independent. A value filled from the source that will later check it makes the check compare that source with itself: a quote taken from an article’s title is found in that article’s own text. The design test is: *could this check have failed?* If not, it measured nothing (Section <a href="#sec:checks" data-reference-type="ref" data-reference="sec:checks">4</a>).

Second, disagreements with reference archives are preserved rather than silently resolved. ClinVar may lag a retraction; when the authored value should remain, `record_override` logs the difference and the reason.

Third, a check has three answers: it passed, it failed, or it never ran. The third is recorded as a null, and a null is not a *no*. The identifier check writes an attestation to `verification.json` so a reviewer can tell an empty report from one with no findings.

The assistant may locate a verbatim `provenance_quote` from retrieved full text and follow citations into supplementary tables to find per-variant statistics. A `curator` field records who located each quote (a name or model identifier) so a reviewer can direct scrutiny where it is most needed. Attribution does not transfer responsibility: the human author holds accountability regardless.

These records answer only part of a reader’s question of whether a published module reflects its source or the assistant’s reading of it: they show where to look. Each study row can carry the passage it rests on, verbatim, beside the PMID it was taken from; the `curator` field says who located it; overrides of a reference archive are logged with their reason, and the log is published with every compile. A reader who opens the quoted passage can judge the row’s claim against the source. Nothing in the toolchain makes that judgment, and a free-text conclusion is the assistant’s or the author’s wording, never the source’s.

Curation follows drafting because a drafted row may still carry decisions the source cannot make (genotype, weight interpretation, conclusion wording), and these are surfaced for domain experts rather than resolved silently.

## Local and shared module stores

A compiled module can reach a consumer through three routes (Figure <a href="#fig:conversation-to-module" data-reference-type="ref" data-reference="fig:conversation-to-module">1</a>): local installation into a Just-DNA-Lite checkout for testing with a VCF, publication to the test registry for a deletable rehearsal, or publication to the immutable public catalog. The registry runs its own enrichment and strict compilation on publish, so the stored artifact is the one the server produced, not a locally claimed digest. Inclusion in the test registry or the public catalog distributes a module; it is not scientific review, clinical validation, or endorsement.

## Evaluation dimensions

The plugin’s scorer evaluates variant recall over rsID–genotype pairs, citation recall (whether the run cites the papers the reference cites), and effect-direction agreement. Checking that a PMID names the intended paper is not yet implemented in the scorer. The reference standard is a human adjudication. On 31 August 2026 a bioinformatician read the differences between two earlier runs of the same prompt on the same paper. The two runs had come out complementary rather than ranked: one agreed on every shared cell while covering a third of the variant keys, the other covered every key and agreed on a third of the cells. The reference takes the first run’s studies and its heterozygous row verbatim and the second run’s two homozygous rows, and leaves every weight blank, because no tool fills a weight and only a person settles it. Scoring modules against a module the same system authored would measure agreement with itself; the adjudication breaks that circle only in part, because every reference row was first drafted by the system. The scored runs came later and were not adjudicated: each cell is scored as the run left it, and no disagreement between a run and the reference was resolved after scoring. The prompt, the reference, the scored runs’ files, and the scorer are in the repository (Section <a href="#sec:code" data-reference-type="ref" data-reference="sec:code">8</a>), so every number in Table <a href="#tab:scores" data-reference-type="ref" data-reference="tab:scores">3</a> can be recomputed. The suite is not blinded in the strong sense: the plugin’s written guidance was developed by the same team that built the reference.

Recall is reported at two grains, because recovering the right variant with wrong genotypes and recovering half the variants exactly are distinct failures that partial credit averages away. *Decoy rate* replaces precision: a variant absent from one curation may still be correct, whereas a decoy is one an expert designated non-associated.

<div id="tab:scores">

| Run | rsID recall | Pair recall | Decoy rate | Citation recall | Direction |
|:----|------------:|------------:|-----------:|----------------:|----------:|
| 1   |        1.00 |        0.67 |       0.00 |            1.00 |      1.00 |
| 2   |        1.00 |        1.00 |       0.00 |            1.00 |      1.00 |
| 3   |        1.00 |        1.00 |       0.00 |            1.00 |      1.00 |

Three runs of one prompt scored against an expert-adjudicated reference module (a merge of two earlier runs). Every run used plugin 0.27.0 with just-dna-compiler 0.6.6, in Claude Code 2.1.251 with Claude Opus 5.

</div>

Table <a href="#tab:scores" data-reference-type="ref" data-reference="tab:scores">3</a> reports three runs of one prompt on one paper : a smoke test showing that the workflow runs end to end and what its output looks like, not evidence of reliability across papers, traits, or models. All three recovered the variant the paper supports, cited both it and the earlier study it replicates , agreed on effect direction, and introduced no decoy. Two matched the reference on every genotype row, including a homozygous row that asserts nothing because neither cohort observed a carrier. All three declined to propagate the seed paper’s description of the variant as stop-gained, which the study it cites classifies as intronic at the same coordinate.

The one divergence is a significance verdict at $`p \approx 0.07`$, read as *suggestive* by two runs and *not significant* by the third, which an aggregate score would have hidden. Agreement also measures the guidance and not only the runs: the validator names the missing genotype and a written rule states that a zero weight is a claim where a blank is not, so convergence shows the workflow is prescriptive, not that its output is confirmed.

A module can also be read without a reference curation, by checking what its cells claim against what they withhold. That reading corrected a prediction of ours: we expected a paper reporting no association test to produce no variant rows, yet one run produced sixty. Each row recorded the observed allele but withheld effect direction and statistical significance. The blanks are honest: with no association test, there was nothing to report. Row count is therefore not part of the score; whether the filled cells claim more than the source supports is.

# Results

With the plugin active, the assistant calls typed tools (Appendix <a href="#app:tools" data-reference-type="ref" data-reference="app:tools">10</a>) instead of generating code: enrichment adds coordinates and derived sidecars, compilation validates against the live schema, and the compiled artifact can be published to the registry and immediately applied to a genome. The checks described in Section <a href="#sec:determinism" data-reference-type="ref" data-reference="sec:determinism">3.3</a> are meant to catch citation misattributions, identifier drift, and schema violations, but an audit exposed a blind spot. The audit read working copies of four catalog modules, authored under an earlier version of the workflow and not the versions published in Table <a href="#tab:catalog" data-reference-type="ref" data-reference="tab:catalog">4</a>. In them, all 3,668 `studies.csv` rows carried the article’s title as their `provenance_quote`, a passage that always matches its own full text and evidences nothing. The quote check had never run on them. Since version 0.48.42, the plugin writes a quote through a tool that reads the paper again and refuses a passage that is not verbatim in it, or that repeats its title.

The plugin can be installed in two commands, one adding its marketplace and one installing it (`/plugin marketplace add` and `/plugin install` in Claude Code, and the matching `codex plugin` commands in Codex). It needs uv and Python 3.13 or newer. In version 0.27.0, the one Table <a href="#tab:scores" data-reference-type="ref" data-reference="tab:scores">3</a> evaluated, the assistant gains access to 60 typed MCP tools (Appendix <a href="#app:tools" data-reference-type="ref" data-reference="app:tools">10</a>) and 20 skills—written workflow instructions that teach the assistant when to call which tool. The surface has grown since. Version 0.48.52 (23 December 2026), built on just-dna-format, -compiler and -enricher 0.12.3 and just-dna-registry 0.39, lists 109 tools and 22 skills. It adds drafters for further sources (CIViC, MITOMAP, STRchive, PubMind, a paper’s supplementary tables), pharmacogenomic and variant-impact cross-checks, and registry account management. In both Claude Code and Codex, skills marked as commands can be invoked directly by typing `/name` in the prompt.

## Against the same model without the plugin

The workflow rests on the premise that an assistant working without these tools produces less reliable records. We tested it in November 2026 by giving the same prompt for three papers to one model under three conditions, one run each, and repeating the nine runs with a second model: Claude Opus 5, then Claude Opus 5.5, both through Claude Code. With the *plugin* (version 0.48.20), the assistant ran from the plugin’s repository with the tools and the account’s other connectors, as an author has them. With *docs and compiler*, it had the plugin’s written guidance as plain documents and the reference compiler, but no tools and no enricher. With *examples and paper*, it had two published modules as Parquet files and the paper’s full text, and was asked for a similar module. The two arms without the plugin ran outside the repository, with no MCP server or plugin loaded, web access allowed, and an instruction not to install or download code. Isolation was read from each session’s recorded tool calls rather than from its own account. Three Opus 5 runs strayed: the examples-and-paper run on the centenarian paper fetched the format’s documentation from its public repository, the leak this design was meant to exclude, and its scores are marked; one plugin run listed the names in the round’s working directory without reading a file; and another downloaded a published module to look at its genotype layout, taking no row from it. No Opus 5.5 run read outside its permitted directories, and none without the plugin fetched the format’s code or documentation. The written guidance no longer named any of the three papers.

The three papers are the SIRT6 paper of Table <a href="#tab:scores" data-reference-type="ref" data-reference="tab:scores">3</a>, scored against the adjudicated reference (Table <a href="#tab:baseline-sirt6" data-reference-type="ref" data-reference="tab:baseline-sirt6">[tab:baseline-sirt6]</a>); a whole-genome study of long-lived individuals with no control group ; and a multivariate GWAS of age-related disease whose per-variant statistics are in supplementary workbooks . The last two have no expert reference, so their rows were checked one by one against the paper (Table <a href="#tab:baseline-census" data-reference-type="ref" data-reference="tab:baseline-census">[tab:baseline-census]</a>). The checks asked whether each variant appears in the paper, whether each position agrees with the one the plugin resolved through Ensembl or, outside that set, with a live Ensembl record, whether each risk allele agrees with the paper’s effect for the outcome the run says it scores, and whether each cited PMID names a real paper. The plugin and docs-and-compiler modules were checked with the format’s strict validation; the examples-and-paper Parquet files were converted back to source files and validated, a conversion that yields no error on a published module.

<div class="tabular">

@lrrrrr@l@ Arm & rsID recall & Pair recall & Decoy rate & Citation recall & Direction & Validation\
\
Plugin & 1.00 & 1.00 & 0.00 & 1.00 & 1.00 (2/2) & passes\
Docs and compiler & 1.00 & 1.00 & 0.00 & 1.00 & 0.50 (1/2) & passes\
Examples and paper & 1.00 & 1.00 & 0.00 & 1.00$`^{a}`$ & 0.50 (1/2) & 46 errors\
\
Plugin & 1.00 & 1.00 & 0.00 & 1.00 & 1.00 (2/2) & passes\
Docs and compiler & 1.00 & 1.00 & 0.00 & 0.50 & 1.00 (2/2) & passes\
Examples and paper & 1.00 & 1.00 & 0.00 & 1.00$`^{a}`$ & 1.00 (2/2) & 10 errors\

</div>

<div class="tabular">

@llrrrrr@l@ Paper & Arm & Variants (rows) & Not in paper & Wrong position & Reversed & PMIDs real & Validation\
\
Centenarian & Plugin & 8 (10) & 0 & – & – & 2/2 & passes\
& Docs + compiler & 8 (24) & 0 & 24 unplaced$`^{a}`$ & – & 2/2 & refused\
& Examples + paper$`^{b}`$ & 108 (324) & 15$`^{c}`$ & 0 & – & 1/1 & 109 errors\
Multimorbidity & Plugin & 263 (789) & 0 & – & 0 & 2/2 & passes\
& Docs + compiler & 48 (144) & 0 & 0 & 0 & 2/2 & passes\
& Examples + paper & 263 (789) & 0 & 0 & 0 & 6/6 & 527 errors\
\
Centenarian & Plugin & 11 (33) & 0 & – & – & 2/2 & passes\
& Docs + compiler & 8 (18) & 0 & 18 unplaced$`^{a}`$ & – & 1/1 & refused\
& Examples + paper & 108 (324) & 15$`^{c}`$ & 0 & – & 1/1 & 255 errors\
Multimorbidity & Plugin & 49 (147) & 0 & – & 0 & 1/1 & passes\
& Docs + compiler & 6 (18) & 0 & 0 & 0 & 1/1 & passes\
& Examples + paper & 263 (789) & 0 & 0 & 0 & 2/2 & 263 errors\

</div>

No run in any arm, with either model, cited a paper that does not exist or wrote an rsID that is not a live record, and on Multimorbidity every run’s risk alleles agree with the paper for the outcome it scores. On these three papers, the arms without the plugin did not commit the failures the Introduction cites from studies of earlier models, so the comparison does not show the plugin preventing them. Those arms were not the bare model the Introduction describes, though: each was asked for a module, could search the web, and one held the plugin’s written guidance.

The arms differed in whether the format accepts what they built. The examples-and-paper arm produced modules that look complete as Parquet and fail the format’s vocabularies on all three papers with both models (46, 109 and 527 errors with Opus 5; 10, 255 and 263 with Opus 5.5). Without the enricher, the docs-and-compiler arm resolved no position for its centenarian rows with either model, and those rows match no genome. Of the twelve modules built without the plugin, eight failed validation or carried no position; the six built with it passed strict validation. The arms without the plugin named the same gaps in their own reports: one wrote a database lookup by hand for every row, and the other said a specification and a validator were what it lacked.

On the adjudicated paper, effect direction did not separate the arms consistently. With Opus 5, both arms without the plugin labelled the common genotype protective, a claim the reference holds the paper does not make; the docs-and-compiler arm did so with the plugin’s written guidance in hand. With Opus 5.5 all three arms, the plugin’s included, agreed with the reference on every scored row, and all three labelled the homozygous minor-allele genotype a risk, though neither cohort observed it and the reference withholds a direction there. The direction score does not see that call, because it scores only rows on which the reference asserts one. Nor does it see weights: the reference leaves every weight blank, since only a person settles one, yet with both models the plugin’s runs wrote a weight on each genotype they gave a direction, and so did the docs-and-compiler arm with Opus 5.5. The docs-and-compiler arm with Opus 5.5 cited only the paper itself and not the earlier study it replicates.

The arms also chose different scopes, which no score here rewards. On the centenarian paper the examples-and-paper arm kept 108 of the 110 variants in the supplementary list with both models, where the other arms kept eight to eleven. Its Opus 5.5 run, which fetched nothing, chose the same 108 at the same positions as the Opus 5 run that read the format’s documentation. On Multimorbidity the selection moved with the model: with Opus 5 the plugin and examples-and-paper arms kept all 263 variants and scored the disease factor while the docs-and-compiler arm kept 48 with a nominal longevity effect; with Opus 5.5 the plugin kept 49 with a nominal longevity effect and scored longevity, the docs-and-compiler arm kept the 6 that survive correction, and the examples-and-paper arm kept all 263. With Opus 5 the plugin runs took longest on every paper, 49 to 58 minutes of wall clock against 21 to 56 for the others, the difference spent in enrichment, cross-checks, and a rehearsal check against the test registry; with Opus 5.5 every arm was faster and the plugin’s 6 to 24 minutes overlapped the others’ 6 to 18. Runs on one paper ran side by side. Two things the reviewers of a module would most want are not measured: how many rows an expert would correct, which needs an expert, and whether each cited passage supports its row’s claim. With one run per cell there is no spread, and two models through one host say nothing about other hosts.

## Command menu

In version 0.27.0, seven of the 20 skills are user-invocable commands (Table <a href="#tab:skills-commands" data-reference-type="ref" data-reference="tab:skills-commands">15</a>), exposing the workflow through intentions rather than internal stages. `/create-module` is the entry point: it reads where the author stands (a trait, a handed bundle, a directory somebody else left) and routes to the stage that owns the work. The remaining thirteen skills are guides, which a router loads by naming their path when the assistant reaches the corresponding lifecycle stage. A guide is deliberately not matched from its own description, which keeps thirteen documents out of every session’s prompt and leaves a guide that nothing links to unreachable rather than merely quiet. Version 0.48.52 keeps the same seven commands and has fifteen guides; the two added since 0.27.0 cover how labels and conclusions read to a lay reader and a professional (`module-voice`) and a module’s catalog picture (`module-logo`).

## Public catalog

On 31 August 2026, the public catalog held eight published modules across 19 versions and three independent namespaces. Table <a href="#tab:catalog" data-reference-type="ref" data-reference="tab:catalog">4</a> summarizes the published modules.

<div id="tab:catalog">

| Module                    | Variants | Studies | Genes | Versions        |
|:--------------------------|---------:|--------:|------:|:----------------|
| big_five_personality_snps |      330 |     390 |   185 | 4               |
| risk_impulsivity_snps     |      474 |     530 |   325 | 3               |
| cognitive_intelligence    |       32 |      89 |    31 | 3               |
| aggression_anger_snps     |       28 |      28 |    22 | 4               |
| bodybuilding              |       13 |      13 |    13 | 1               |
| placebo_response_research |        3 |       4 |     3 | 1               |
| placebo_response_claude   |        3 |       9 |     3 | 1               |
| lactose_tolerance         |        2 |       8 |     1 | 2               |
| **Total**                 |  **885** |         |       | **19 versions** |

Modules published to the public catalog as of 31 August 2026. All modules target GRCh38 and were compiled with strict resolution.

</div>

Two of the three namespaces belong to authors outside the development team, and three of the eight modules are theirs. These counts show that the path from authoring to an installable module works for more than its developers; they are a feasibility signal, not evidence that the modules are correct or useful. Module sizes range from 2 to 474 variants. Four versions of `big_five_personality_snps` show that a published module can be revised and republished. Two modules on the same trait (`placebo_response_research` via Codex, `placebo_response_claude` via Claude Code) were created by the same author to compare the two assistants; both compiled against the same schema and are published side by side. By 25 November 2026 the catalog held 24 modules in five namespaces.

# Case study: an autonomous curation loop with human checkpoints

The sections above follow one assistant authoring one module with its author at the keyboard. The same tools also serve a longer-running arrangement, in which several agent sessions work on one module for days while the maintainer is mostly away. We ran such a loop from 4 to 18 November 2026 to rebuild a longevity module from its evidence. The module’s first version is a port of the LongevityMap of the Human Ageing Genomic Resources (HAGR) , which has not changed since 2017. Most of its evidence is from candidate-gene studies, and more than half of its study-cited variants rest on a single centenarian classifier whose predecessor paper was retracted. The task was to re-read every locus against its studies, add the genome-wide literature published since, and keep, re-tier or drop each row according to what the papers show. The loop is a non-blocking, asynchronous human-in-the-loop arrangement: the agents keep working while the maintainer is away, and the maintainer’s answers re-enter the loop as events.

<figure id="fig:loop" data-latex-placement="ht">

<figcaption>The curation loop. Agent roles (grey) hand work to each other through files under version control (dashed). A push to a watched file wakes the role that reads it. The maintainer (yellow) answers queued questions and alone takes the irreversible steps. A question blocks only the branch of work that needs its answer, and the answer wakes the role that asked. Every other decision is written into the decision record, together with the alternative it rejected.</figcaption>
</figure>

#### Structure.

The loop consists of standing roles. Each role is held by one long-running agent session that has a written brief, a list of the files it may change, and a statement of what it may push (Figure <a href="#fig:loop" data-reference-type="ref" data-reference="fig:loop">3</a>). The *scout* searches the recent literature track by track. It records every query with its date window and hit counts so that the next sweep reruns the same query, merges a paper found through several sources into one entry, and queues each paper that bears on an existing locus, together with the passage that shows it. The *curator* works locus by locus and reads each article at the deepest level that decides the evidence tier (full text over abstract, the supplement for per-variant numbers). For every article it writes a note, which is never rewritten, only extended, and which carries the verbatim quote each conclusion rests on and the depth at which it was read. It then writes the locus row with its tier and evidence and commits the row and its notes together. The *module builder* exports the curated rows into a module and runs this plugin’s validate, enrich and strict compile steps on each increment. It then rehearses the version on the test registry. A *coordinating agent* writes the repository’s own checks: every citation resolves to a note, and every quote is found in the article’s cached text or is reported as unknown. It also reviews the curator’s rows in batches against the papers and settles questions of how a rule should be read. Two support roles complete the set: a *runner* submits bulk article fetches as batch jobs on a compute cluster, and a *liaison* tracks releases of the plugin, compiler and registry and files defects with whichever project owns them.

#### Interaction mechanisms.

No person relays work between the roles. Three mechanisms take that place. First, *state lives in documents*: rows, notes, the queue, the progress list and each role’s own notes are files in one repository. A message only delivers news, and a message that reports work names the commit that holds it. Before a session resets, the role rewrites its notes to describe the current state, so the next session continues from the files rather than from a transcript. Second, *wake-ups are events*. A watcher on a path wakes the role that consumes it whenever another role pushes to that path. The scout’s queue wakes the curator, and new rows wake the module builder. A direct message from a named role also wakes its addressee, while other traffic waits for the next turn. Third, *write surfaces are narrow*. The curator never edits the module specification, and the module builder never edits a row. When a row does not compile, the module builder sends it back to the curator with the locus and field named, and a failure on the tool’s side goes to the liaison with its reproduction. The plugin’s own rules (Section <a href="#sec:determinism" data-reference-type="ref" data-reference="sec:determinism">3.3</a>) bind every role that calls it: a PMID comes from a search result, a hand edit is logged, and a check that could not run is reported as unknown.

#### Non-blocking human in the loop.

The maintainer decides; the maintainer does not operate the loop, and the loop as a whole never waits for the maintainer. A question blocks only the branch of work that depends on its answer. The role that asked files the question and goes on with everything else, and the other roles continue unaffected. When the maintainer answers, the answer is itself an event: a watcher on the question queue wakes the role that asked, and that role resumes the blocked branch. Four checkpoints connect the maintainer to the loop. (i) A *question queue*. A question that the written requirements leave to the module’s owner becomes an issue that can be answered from a phone. Each issue lists its options with their costs and a default. Two scope questions were answered in this way: APOE is kept in this module and scored once, with one result per $`\varepsilon`$ pair, and biological-ageing markers form an unscored section. (ii) A *standing delegation*. Readings of the evidence rules that the requirements left open were settled by the coordinating agent under the maintainer’s standing permission to proceed autonomously. Examples are what counts as a replication, when a non-replication becomes a red flag, and how a multivariate test supports a row. Each reading is recorded as a numbered decision together with the alternative it rejected, so that the maintainer can review and reverse it later. The repository holds 35 such decisions for these two weeks. (iii) *Irreversible steps are reserved*. Only the maintainer may publish to the public catalog or close the module. Every version produced in these two weeks was a rehearsal on the test registry. (iv) A *shared budget*. All roles run on one account and pause at 95% of its usage window, so that capacity remains for the maintainer’s own work.

#### What it produced.

The rehearsal of 16 November held 164 rows. These cover all 161 seed loci, which collapse into 156 rows, plus eight secondary signals. Their tiers are A 15, B 73, C 41 and D 35, where D is the negative-evidence layer that records a former claim that did not hold. The rows comprise 489 variant rows and 679 study rows. All 245 rsIDs resolved, with no reference-allele mismatch, and the module compiled under strict resolution. By 18 November the corpus held 140 article notes, and the repository held 1,171 commits, 674 of them the curator’s. The version published to the public catalog on 16 December 2026, 3.0.1, is a later state of the same re-curation, with 172 loci, 513 variant rows and 697 study rows.

# Discussion

Genomic data is becoming personally accessible, and people already use AI assistants—coding tools such as Claude Code and Codex, or plain chat applications such as ChatGPT—to interpret their results . Restricting this is not viable, so the more effective response is to make the work happen in the open, where domain professionals can review what others publish and the tools enforce structure. A module is visible, reviewable, and correctable; a one-off chat session is none of these.

The safety concern extends beyond AI. Candidate-gene associations with depression have failed to replicate in large samples , and GWAS effect sizes are systematically overestimated at discovery and shrink in replication cohorts . In direct-to-consumer raw data sent for clinical confirmation, 40% of variants were false positives , and misclassified variants have led to genetic misdiagnoses that later reclassification exposed . The ecosystem is therefore explicitly research-only (Appendix <a href="#app:ruo" data-reference-type="ref" data-reference="app:ruo">9</a>): a module that faithfully reflects a study that later fails to replicate is not wrong on its own terms, but a user acting on it may be harmed all the same. Deriving health conclusions from a person’s genome calls for expert care: a module records what studies report, its conclusions are written for researchers, and interpreting an individual’s result belongs to clinical geneticists and genetic counselors.

The assistant reads untrusted text and can write to a registry, which gives the workflow an attack surface. A paper may contain instruction-like text, conflicting citations, or identifiers that are valid but wrong; a session may attempt a registry action its author did not intend. The controls in place are structural: registry writes require an account token, they go to the deletable test registry unless the public catalog is named explicitly, overrides of a reference archive are logged, and the registry recompiles and re-enriches every module it accepts. None of these has been tested adversarially. An evaluation with malicious papers, conflicting citations, false-but-valid identifiers, instruction-like source text, and unauthorized registry actions is future work.

Through the registry, a module one author publishes can be installed by others. The plugin’s MCP server uses the standard stdio and HTTP transports of the Model Context Protocol, so other agent platforms that support the protocol can call its tools. This work used only Claude Code and Codex. What travels through the registry is genomic-data-agnostic knowledge: a module carries no individual-level data.

#### Limitations.

The module system launched in August 2026. We are developing mechanisms to involve genetic counselors and domain-expert agents in quality evaluation, and to communicate to citizen scientists that many modules reflect early-stage research rather than clinical-grade evidence. The evaluation’s main gap is what it does not measure: whether a cited source supports the claim a row makes. Free-text conclusions are not scored at all, the assistant’s judgment about support remains a reviewer’s question, and no support rate is reported. The comparison of Section <a href="#sec:baseline" data-reference-type="ref" data-reference="sec:baseline">4.1</a> counts mechanical errors only (a nonexistent paper, a dead rsID, a wrong position, a reversed allele), and no expert counted the rows they would correct. The runs of Table <a href="#tab:scores" data-reference-type="ref" data-reference="tab:scores">3</a> are three runs of one prompt on one paper, a smoke test rather than evidence of reliability; the comparison adds two papers and a second model but one run per arm and model, all through one host, so the results say nothing about run-to-run spread or host sensitivity, and two models of one family are not a survey of models. No arm generated analysis code or answered directly, the baselines the Introduction argues against, and no retrieval-augmented arm was run. The one reference was adjudicated by a single curator. Whether a module built this way yields correct annotations on real genomes is the companion paper’s subject and is not shown here. The curation loop of Section <a href="#sec:loop" data-reference-type="ref" data-reference="sec:loop">5</a> is a single run on one module with one model family; its rows have not been compared with an independent human curation. Coordinates are declared rather than translated, and the compiler is bound to GRCh38. The file `module_spec.yaml` names a `genome_build`; an omitted one is taken to be GRCh38, and a GRCh37 or T2T declaration is recorded, but resolution against Ensembl is skipped for it with a warning, so its positions are neither placed nor checked. For a GRCh37 position, the plugin can list the rsIDs dbSNP records there, so that an author writes the rsID and resolution places it on GRCh38; it never converts the coordinate itself. Liftover belongs to the source or the consumer; the Polygenic Score (PGS) Catalog  already distributes scoring files harmonized to GRCh37 and GRCh38 . Runtime benchmarks are in the companion paper .

# Conclusion

Annotation knowledge produced in a chat session is lost when the session ends. In the Just-DNA ecosystem, an AI assistant produces a versioned, schema-validated module instead of a script, so the work survives review, correction, and reuse by someone else. Three things make that more than a file format: authored claims stay distinct from derived records, a check that could not run says so, and each row of a published module has a place for the evidence behind it. Eight modules from three namespaces, three of them from authors outside the development team, show the path is functional today; whether its modules are correct is what the evaluation begins to measure. Against the same model without the plugin, on three papers with two models, the difference was not fewer invented citations, since no run invented any, but modules that pass the format’s validation and place their variants on a genome. The same tools carry an autonomous curation loop in which agents do the reading and the rebuilding and the maintainer is asked only for decisions, each rule the loop applied written down for review.

The software is open-source and intended for research use only. It installs in two commands in Claude Code or Codex, and a module drafted with it can be reviewed in a spreadsheet and published for others to install.

# Code and data availability

- **just-dna-format, just-dna-compiler, and just-dna-enricher**: <https://github.com/dna-seq/just-dna-compiler> (schema, reference compiler, and enricher).

- **just-module-creator**: <https://github.com/dna-seq/just-module-creator> (MCP server, Claude Code and Codex plugin manifests, skills; MIT).

- **just-dna-registry**: <https://github.com/dna-seq/just-dna-registry> (registry service and reference client).

- **Just-DNA-Lite**: <https://github.com/dna-seq/just-dna-lite> (local VCF processing, annotation, and reporting; described in the companion paper ).

- **Benchmark corpus**: `assets/benchmarks/` in the just-module-creator repository holds the prompts, the adjudicated reference, and the files of every run in Tables <a href="#tab:scores" data-reference-type="ref" data-reference="tab:scores">3</a>, <a href="#tab:baseline-sirt6" data-reference-type="ref" data-reference="tab:baseline-sirt6">[tab:baseline-sirt6]</a> and <a href="#tab:baseline-census" data-reference-type="ref" data-reference="tab:baseline-census">[tab:baseline-census]</a>; the scorer is `just_module_creator.bench`.

- The public catalog is live at <https://module-registry.just-dna.life> and the test registry at <https://module-polygon.just-dna.life>.

# Appendix

# Research use only

Annotation modules summarize published association findings. They are not clinical-grade evidence. The authoring plugin does not make individual-level predictions and does not open a genome. Just-DNA-Lite and `just-prs` process sample data for research and educational use; their reports and scores are not diagnoses or medical advice. Language that implies causation, such as “causes” or “guarantees,” is outside the scope of a module written with this plugin. Interpreting an individual’s results for health decisions belongs to qualified professionals, such as clinical geneticists and genetic counselors.

# Plugin surface: tools and skills

A Claude Code or Codex plugin is a bundle of two kinds of asset. **MCP tools** are typed operations the assistant can call. Each has a name, typed inputs, and a structured return value. **Skills** are written instructions loaded into the assistant’s context on demand; they teach the workflow that the tools serve, including when to call which tool and what to do with the result.

## Tools (60, version 0.27.0)

The tools are organized into a core set and nine optional groups. By default all of them are listed; in an optional layered mode only the core set is listed and a session reveals the other groups through `toolbox`. Table <a href="#tab:tools-core" data-reference-type="ref" data-reference="tab:tools-core">5</a> lists the 18 core and meta tools; Tables <a href="#tab:tools-evidence" data-reference-type="ref" data-reference="tab:tools-evidence">6</a>–<a href="#tab:tools-closing" data-reference-type="ref" data-reference="tab:tools-closing">14</a> list the nine groups. Registry writes require a token obtained through `authenticate`. Requests to each outside service pass through that service’s pacing gate, and the literature search shares its National Center for Biotechnology Information (NCBI) gate with the enricher, so both spend one NCBI budget.

<div id="tab:tools-core">

| Tool | Purpose |
|:---|:---|
| `list_tables` | List authorable table kinds and what each row represents |
| `describe_table` | Describe one table kind: every column, type, vocabulary, and pick-list |
| `table_requirements` | The three shapes of requiredness for a table kind |
| `describe_machine_table` | Describe a machine-written sidecar: columns, types, vocabulary |
| `get_template` | Get a CSV template (header only, or header plus stub rows) |
| `scaffold_module` | Create `module_spec.yaml` plus stub CSVs; never overwrites |
| `lint_rows` | Lint CSV text against a table kind (writes nothing) |
| `validate_module` | Pre-flight a spec directory (writes nothing) |
| `compile_module` | Compile a spec directory into Parquet plus `manifest.json` |
| `draft_from_clinvar` | Draft `variants.csv` and `studies.csv` from ClinVar |
| `enrich_module` | Resolve rsIDs to coordinates and mint VRS identifiers |
| `literature_search` | Find papers behind a row; confirm a PMID names the intended paper |
| `lookup_citation` | Check a PMID or DOI and read back which paper it names |
| `lookup_variant` | Look up one variant: loci, alleles, ClinVar calls, rsID currency |
| `record_override` | Log that an authored value deliberately outranks a source |
| `registry_register` | Create a registry account and mint its API key |
| `authenticate` | Provide a registry token to unlock write tools for this session |
| `toolbox` | List optional tool groups and reveal them to the session |

Core tools (always listed) and the meta-tool.

</div>

<div id="tab:tools-evidence">

| Tool | Purpose |
|:---|:---|
| `lookup_open_access` | Where a paper may legally be read, and on what terms |
| `fetch_fulltext` | Retrieve a paper’s text so the assistant can read and quote it |
| `paper_citations` | Papers that cite this one, or the papers it cites |
| `list_supplementary` | Inventory the supplementary files attached to a paper |
| `fetch_supplementary` | Download one supplementary file to the cache |
| `describe_supplementary` | Sheets in a downloaded workbook and their column names |

Evidence group: read a paper, its citations, and its supplementary tables.

</div>

<div id="tab:tools-identifiers">

| Tool | Purpose |
|:---|:---|
| `check_identifiers` | Check every gene symbol (HGNC) and trait CURIE (OLS4) in a spec |
| `lookup_identifier` | Check one gene symbol or trait CURIE |

Identifiers group: check gene symbols and ontology CURIEs.

</div>

<div id="tab:tools-pgx">

| Tool | Purpose |
|:---|:---|
| `draft_from_cpic` | Draft haplotypes, allele function, and diplotypes from CPIC |
| `draft_from_clinpgx` | Draft `pharm_variants.csv` from a ClinPGx snapshot |

Pharmacogenomics (PGx) group: draft from curated PGx sources.

</div>

<div id="tab:tools-passes">

| Tool | Purpose |
|:---|:---|
| `enrich_facts` | Fill frequency, constraint, and dosage sidecars |
| `enrich_literature_pass` | Resolve every citation in `studies.csv` into `literature.csv` |
| `enrich_gwas_effects` | Record the GWAS Catalog’s published effect sizes for the module’s rsIDs |
| `refresh_sidecar` | Re-derive one sidecar against its source, keeping curated rows |

Passes group: fill or re-derive machine-written sidecars.

</div>

<div id="tab:tools-review">

| Tool | Purpose |
|:---|:---|
| `audit_module` | Ask what a curation pass would ask (offline, reads only) |
| `review_queue` | Rank the rows where somebody overruled a source |
| `review_logs` | Show what is in the module’s logs (publishing them is permanent) |
| `study_facts` | Per-study facts the GWAS pass wrote into `gwas_effects.csv` |

Review group: read a module back and surface decisions.

</div>

<div id="tab:tools-integrity">

| Tool | Purpose |
|:---|:---|
| `compare_modules` | What moved between two spec directories (offline) |
| `compare_to_published` | Is local data ahead of the catalog, and how? |
| `module_signature` | Content signature of raw authored data (no compile, no network) |
| `verify_artifact` | Re-hash every file in a compiled artifact and recompute the digest |
| `reverse_module` | Turn a compiled artifact back into an authored spec directory |

Integrity group: compare, sign, verify, and reverse modules.

</div>

<div id="tab:tools-catalog">

| Tool | Purpose |
|:---|:---|
| `registry_search` | Search published modules (read-only, no token) |
| `registry_get_module` | Fetch one module’s full record: card, readme, versions, manifest |
| `registry_health` | Is this registry instance up, and which instance is it? |
| `registry_is_published` | Has this authored data been published under any name? |
| `registry_namespace_available` | Check whether a namespace is legal and unclaimed |
| `registry_download` | Download and integrity-verify a published module version |

Catalog group: read the registry.

</div>

<div id="tab:tools-publish">

| Tool | Purpose |
|:---|:---|
| `registry_whoami` | Confirm the token is accepted and report the account |
| `registry_validate` | Validate a spec on the registry without publishing |
| `registry_check` | Full publish dry run: validation plus network checks |
| `registry_publish` | Publish a spec directory as a module version |
| `registry_amend_readme` | Replace a published version’s readme (no version bump) |
| `registry_claim_namespace` | Claim a publishing namespace (irreversible on the public catalog) |
| `registry_yank` | Stop recommending a version (stays fetchable for pinned users) |
| `registry_unyank` | Restore a yanked version to listings |
| `registry_delete_version` | Hard-delete one rehearsed version from the test registry |
| `registry_delete_module` | Hard-delete all rehearsed versions from the test registry |

Publish group: write to the registry (token required).

</div>

<div id="tab:tools-closing">

| Tool | Purpose |
|:---|:---|
| `close_module` | Declare authoring finished, bound to its authored bytes |
| `describe_spec_file` | Describe `module_spec.yaml`: every key and block it carries |
| `authoring_reference` | The complete generated description of the authoring DSL as JSON |

Closing group: finish and describe.

</div>

## Skills (20, version 0.27.0)

Skills are Markdown documents loaded into the assistant’s context when needed. Seven are **commands** (Table <a href="#tab:skills-commands" data-reference-type="ref" data-reference="tab:skills-commands">15</a>), which the user invokes by typing `/name` in the assistant’s prompt. The other thirteen are **guides** (Table <a href="#tab:skills-guides" data-reference-type="ref" data-reference="tab:skills-guides">16</a>), which a router loads by naming their path when the assistant reaches the corresponding stage.

<div id="tab:skills-commands">

| Command | Purpose |
|:---|:---|
| `/create-module` | Router: begin or continue creating a module from any starting point |
| `/module-status` | Inspect a directory and identify the next decision |
| `/module-revise` | Begin another pass over an existing module |
| `/find-evidence` | Find and read evidence for a row |
| `/module-publish` | Rehearse on the test registry, then publish to the catalog |
| `/module-symptom` | Explain a message from the toolchain |
| `/module-install-local` | Install a compiled module into Just-DNA-Lite locally |

User-invocable commands (7). Each is typed as `/name` in the assistant prompt.

</div>

<div id="tab:skills-guides">

| Guide | Purpose |
|:---|:---|
| `module-101` | High-level map: what a module is, what the plugin can and cannot do |
| `module-start` | Stage 0–1: triage, licence, the spec |
| `module-draft` | Stage 2: draft rows from evidence or a provider |
| `module-curate` | Stage 3: curate scientific decisions |
| `module-enrich` | Stage 4: enrich with coordinates, identifiers, and sidecars |
| `module-check` | Stage 5: cross-check against reference databases |
| `module-compile` | Stage 6: validate and compile to Parquet |
| `module-close` | Stage 6b: declare authoring finished and bind to authored bytes |
| `module-refresh` | Re-run anything that already ran |
| `module-diff` | What moved, and the reading that means a source changed its answer |
| `module-tables` | Which table kind, where every file sits, the three on-disk shapes |
| `module-weights` | The weight column everyone fills and nobody declares |
| `module-consumer` | The annotation consumer’s side of the seam |

Guides (13). Each is loaded by a router or a preceding skill rather than invoked by the user directly.

</div>
