# The CLI surface

| Section | Answers |
|---|---|
| [What is wrapped, and what is not](#what-is-wrapped-and-what-is-not) | task → MCP tool → CLI equivalent, and what only the CLI can do |
| [`just-dna-compiler`](#just-dna-compiler-offline-never-fetches) | scaffold, template, validate, compile, signature, reverse, keygen, sign, close, verify, sweep |
| [`just-dna-enricher`](#just-dna-enricher-the-only-tier-that-fetches) | enrich, the fact passes, the three drafters, the cross-checks, `hint recover`, `vrs mint` |
| [`registry-client`](#registry-client) | the client commands, which instance it drives, and what the CLI still owns alone |
| [Environment](#environment) | the variables the enricher reads straight from the process environment |
| [Python, when neither CLI nor tool is enough](#python-when-neither-cli-nor-tool-is-enough) | the import-only surface, and where the row models live |

The MCP server wraps the authoring loop. Everything else is still CLI-only, and the CLIs remain the
fallback whenever a tool is unavailable (no MCP server configured, an older server, a flag the
wrapper does not expose).

Upstream's messages name its CLI commands (*"Run `just-dna-compiler close <spec-dir>`"*). A result
that carries one also carries `on_this_surface`: which tool here does that command, or that none
does and why. The message itself is left as upstream wrote it.

Install: `pip install just-dna-enricher` pulls the compiler and the format tier. Python ≥ 3.13.

## What is wrapped, and what is not

| Task | MCP tool | CLI |
|---|---|---|
| choose a table, learn its columns | `list_tables`, `describe_table`, `table_requirements` | `describe`, `requirements`, `reference` |
| templates, scaffolding | `get_template`, `scaffold_module` | `template`, `stub`, `scaffold` |
| lint authored rows | `lint_rows` | `hint <kind> --file F` |
| validate / compile | `validate_module`, `compile_module` | `validate`, `compile` |
| declare authoring finished | `close_module` | `close` (add `--private-key` to sign it) |
| place an image as the module's logo, its bytes checked | `place_logo` | — (a file copied in by hand; nothing checks it) |
| resolve coordinates | `enrich_module` | `enrich` |
| signature / integrity / round-trip | `module_signature`, `verify_artifact`, `reverse_module` | `signature`, `verify`, `reverse` |
| identifier currency | `check_identifiers`, `lookup_identifier` | `check-identifiers`, `hint gene/trait` |
| variant + citation lookup | `lookup_variant`, `lookup_citation` | `hint variant`, `hint citation` |
| **literature search** | `literature_search` | — (nothing upstream searches) |
| **open access + full text** | `lookup_open_access`, `fetch_fulltext` | — |
| **citation graph** | `paper_citations` | — |
| registry search / read / publish | `registry_search`, `registry_get_module`, `registry_download`, `registry_publish` | `registry-client list / download / publish` |
| what published modules say about a variant or gene (registry 0.31) | `registry_claims` | `registry-client variant`, `registry-client gene` |
| **would this publish** (dry run, no version spent) | `registry_check`, `registry_validate` | `registry-client check`, `registry-client validate` |
| already published under any name | `registry_is_published` | `registry-client signature` + `find-by-hash` |
| instance up, and which mode is it | `registry_health` | `registry-client version` (or `curl /health`) |
| fix a published readme / logo / changelog | `registry_amend_readme`, `registry_amend_version` | `amend-readme`, `amend-changelog`, `amend-logo` |
| reword a published card's subtitle (no version) | `registry_set_subtitle` | `registry-client set-short-description` |
| members of a namespace or organisation; your or an organisation's profile | `registry_members`, `registry_profile` | — |
| reviews and stars | `registry_reviews` (read), `registry_review`, `registry_star` | — |
| drafting from a source | `draft_from_clinvar`, `draft_from_cpic`, `draft_from_clinpgx`, `draft_from_civic`, `draft_from_mitomap`, `draft_from_pubmind`, `draft_from_strchive`, `draft_from_supplement`, `draft_from_gwas` | `draft-panel`, `draft`, `draft-clinpgx`, `civic`, `mitomap`, `pubmind`, `draft-repeats`, `draft-model-terms`, `draft-gwas` |
| fact passes | `enrich_facts`, `enrich_literature_pass` | `frequencies`, `gene-metrics`, `dosage`, `literature` |
| **signing** | — | `keygen`, `sign` (and `close --private-key`) |
| PGx cross-checks | `check_pgx`, `check_clinpgx` | `pgx`, `clinpgx check` |
| a drug claim vs five regulators' labels | `check_drug_labels` | `clinpgx check-labels` |
| `acmg_sf` vs the ACMG SF list | `check_acmg` | `check-acmg` |
| repeat bands vs STRchive | `check_repeat_bands` | `check-repeat-bands` |
| which papers an index holds per locus | `check_literature_coverage` | `litvar coverage` |
| which variants a literature index holds under a gene | `lookup_litvar_gene` | `litvar gene` |
| a module's variants vs AlphaGenome's impact scores | `check_variant_impact` | `alphagenome check` |
| **fact tables from ClinGen / ClinVar / STRchive** (first fill or re-derive) | `refresh_sidecar(sidecar="gene_validity.csv")`, `refresh_sidecar(sidecar="clinical_assertions.csv")` | `gene-validity`, `strchive-validity`, `assertions` |
| **published GWAS effect sizes** | `enrich_gwas_effects` | `gwas` |
| **a named study's harmonised tests, null results included** (0.14) | `enrich_gwas_summary_stats` | `gwas-summary-stats` |
| **which rsID sits at a GRCh37 coordinate** | `lookup_old_assembly` | `hint recover` |
| **locus-to-gene, colocalisations, consequences** (Open Targets) | — | `opentargets enrich` |
| **LD between a study's proxy rsID and its lead** | — | `ld-pairs` |
| **where ClinVar-GKM places one allele** | — | `clinvar-gkm lookup` |
| **snapshot building** | — | `clinvar build`, `clinpgx build`, `acmg build`, `cache pull`; `clinvar citations --vcv-xml PATH` / `--download-vcv-xml` (RM495's assertion-method roles) |
| **a lane's bytes against its manifest or published release** (`--repair` moves differing files aside for a pull, the host's step) | `verify_caches` (no repair) | `cache verify` |
| **indexing a host's GRCh38 FASTA** for offline indels | — | `fasta index` |

Two 0.12 arguments are left out on purpose, on §5's deployment ground. **`--vcv-xml` / `--download-vcv-xml`**
build a ClinVar lane's citation roles: snapshot building, a host's step like the rest of that row; an author gets
the roles by pulling the published lane (`module-draft`). **`enrich --dbsnp-history-cache DIR`** picks one history
directory for a run; `enrich_module` takes no per-call lane directory (its Ensembl cache is pinned too) and reads
each lane where its variable points (`JUST_DNA_DBSNP_HISTORY_CACHE`, set once by `remember_setting` or the host),
so two runs of one module read the same history snapshot unless that setting moved.

## `just-dna-compiler` (offline, never fetches)

| Command | Does |
|---|---|
| `scaffold <dir> --kind K --name N` | create `module_spec.yaml` + a stub CSV per kind. Never overwrites. `--rows`, `--dry-run` |
| `template <kind>` / `stub <kind>` | header-only CSV / header plus placeholder rows |
| `requirements <kind>` | always / one-of / never-empty-defaults / optional. `--json` |
| `describe <kind>` | full JSON: columns, vocabularies, pick-lists, requirements |
| `reference` | every model at once. `--summary`, `--schemas` |
| `hint <kind> --file F` | inspect authored rows; report wrong / rewritten / left-to-you. Writes nothing |
| `validate <dir>` | full pre-flight, exit 1 if invalid. `--strict/--best-effort` — pass the mode you will compile with |
| `compile <dir> <out>` | parquet + `manifest.json`. `--strict`, `--compression`, `--compiled-by` |
| `signature <dir>` | the content signature of the raw authored data — no compile, no reference |
| `reverse <artifact> <out>` | artifact → authored spec DSL. `--resolution/--no-resolution`, `--genome-build` |
| `keygen --out key.pem` | Ed25519 key; prints the public key `verify` pins |
| `sign <dir> --private-key K` | signs `artifact.digest`, writes the signature into the manifest |
| `close <dir>` | write the `closure` into `verification.json`, bound to the authored bytes. `--by`, `--private-key`. Refuses a spec that does not validate; does **not** refuse on warnings |
| `verify <dir>` | re-hash every file, recompute the digest, check the signature. `--public-key`, `--no-require-marketplace`, `--check-inputs/-logs/-provenance/-logo/-readme/-derived` |
| `sweep BEFORE AFTER` | what a *release* changed about compiled output, per axis. `--spec-root`, `--release` (runs the release gate: a measured movement no `ReleaseRecord` declares exits 1), `--json`. It needs the previous release actually installed, so it is a release-sequence command rather than a test — and it is the producer's, not an author's |

**`verify`'s `--require-marketplace` defaults to on, and that is the registry's policy, not yours.**
A bare `verify` rejects every locally-compiled module — ours included — because it demands
`compiled_by == marketplace-server`, which a local compile never carries (`compile_module` writes
`just-module-creator <release>`; the bare CLI leaves it null). It is a fork, one policy per install route; the
guarantee that is actually load-bearing is the pinned `--public-key`.

Use the `just-dna-enricher` entry point rather than `python -m just_dna_enricher.cli`, which is
missing three commands.

**Never pass `--no-resolve` (`resolve_with_ensembl=False`) with a `resolution.csv` beside the spec.**
The flag reads as "do not use Ensembl" and is actually the master switch for resolution of *every*
kind, so the compile succeeds and writes a module whose every row has no `chrom`/`start`. The MCP
`compile_module` tool cannot reach that branch; the CLI can.

## `just-dna-enricher` (the only tier that fetches)

| Command | Does |
|---|---|
| `enrich <dir>` | → `resolution.csv`. `--strict`, `--offline`, `--no-clinvar`, `--no-gnomad`, `--no-vrs`, `--no-verify-ref/-clinsig/-rsids`, `--keep-par-twin`, `--ensembl-cache`, `--clinvar-cache`, `--sequence-uri fasta+file:///…` (offline left-alignment against a host FASTA), `--no-answer-store` |
| `frequencies <dir>` | → `frequencies.csv` from gnomAD. `--populations`, `--dataset`. Online only |
| `gene-metrics <dir>` | → `gene_metrics.csv` constraint. Snapshot first, live API as fallback |
| `dosage <dir>` | ClinGen dosage rows onto `gene_metrics.csv`. `--use`, `--url` |
| `literature <dir>` | → `literature.csv`. `--fulltext/--no-fulltext`, `--doi/--no-doi` |
| `draft <dir> --gene G` | CPIC → the three PGx tables. `--drug`, `--allele`, `--population`, `--use`, `--dry-run` |
| `draft-panel <dir> --gene G` | ClinVar → `variants.csv` + `studies.csv`. `--snapshot`, `--offline`, `--clin-sig`, `--min-review-stars`, `--max-citations`, `--use`, `--download/--no-download`, `--dry-run` |
| `draft-clinpgx <dir> --snapshot S` | ClinPGx → `pharm_variants.csv`. `--gene`, `--drug`, `--min-evidence-level`, `--use`, `--dry-run` |
| `check-identifiers <dir>` | trait CURIEs (OLS4), gene symbols (HGNC). `--no-traits`, `--no-genes`. Writes no authored cell — but it **does** record that the question was put, into `verification.json`, unconditionally |
| `gene-validity <dir>` | → `gene_validity.csv` from ClinGen / GenCC |
| `strchive-validity <dir>` | STRchive's locus grades → rows of `gene_validity.csv`, submitter `STRchive`. `--offline`, `--rederive` |
| `assertions <dir>` | → `clinical_assertions.csv` from ClinVar |
| `gwas <dir>` | → `gwas_effects.csv` from the GWAS Catalog. It deliberately does **not** fill `weight`. Budget is a request per page of associations for each variant plus one per distinct study they name; `--no-study-facts` drops the study requests |
| `hint recover` | which rs-number GRCh37 dbSNP records at an hg19/GRCh37 coordinate. Reports, never fills |
| `check-acmg <dir>` | `acmg_sf` vs the ACMG SF list. `--sf-list` (strongly preferred), `--offline`, `--url`. Records the question like `check-identifiers` |
| `pgx <dir>` | `function_status` vs PharmVar + CPIC. `--no-pharmvar`, `--no-cpic`, `--use`. Wrapped as `check_pgx`, without `--strict`, which upstream stores and never reads |
| `clinpgx check <dir> --snapshot S` | `pharm_variants.csv` vs the ClinPGx snapshot, offline-capable. Wrapped as `check_clinpgx`; `snapshot` optional there too |
| `check-repeat-bands <dir>` | an authored repeat band table vs STRchive. Reads a provisioned snapshot with no flag |
| `clinpgx check-labels <dir>` | a drug claim vs five regulators' labels. Wrapped as `check_drug_labels`; `use` is required there, as on the other PGx checks |
| `alphagenome check <spec>` | a module's variants vs AlphaGenome's precomputed impact scores. Reports, never repairs; offline unless `--threshold` names a cut the local snapshot cannot decide, and it refuses to refine more than `--refinement-cap` rows over the network. Wrapped as `check_variant_impact`; an rsID-only row is scored at its `resolution.csv` placement where that names a usable locus and the genotype calls one of its ALTs |
| `litvar coverage\|gene` | which papers a variant-literature index holds for a module's alleles, and at which tier. Reports only. Wrapped as `check_literature_coverage` and `lookup_litvar_gene` |
| `draft-repeats <dir>` | STRchive → `repeat_alleles.csv` identity rows |
| `draft-gwas <dir> --gene G \| --trait EFO` | the local GWAS Catalog lane → identity-only `variants.csv` stubs (rsid, gene) for a gene or one exact trait, then the `gwas` pass over the same lane. Refuses over `--max-variants` before writing. Wrapped as `draft_from_gwas` |
| `gwas-summary-stats <dir> --study GCST…` | → `gwas_summary_stats.csv`: each named study's harmonised test of each module variant, matched by GRCh38 position from `resolution.csv` and the allele pair; a missing pair is untested, never no effect. Range reads where the file is indexed, else a whole-file stream under `--max-stream-mb`. Wrapped as `enrich_gwas_summary_stats` |
| `draft-model-terms <dir> --file F --model M --source S --use U` | a paper's supplementary table → `model_terms.csv` for one local score, plus its `meta.csv` outcome; strand checked against Ensembl, an unsettled term stubbed |
| `hint variant\|citation\|trait\|gene` | look up one identifier. Writes nothing. `--json`, `--offline`, `--ambiguity`, `--frequencies` |
| `vrs mint <dir>` | stamp `ga4gh:VA.…` ids onto `resolution.csv` (substitutions offline, indels online) |
| `enrich-and-compile <dir> <out>` | enrich + compile in one call. `--frequencies`, `--gene-metrics` |
| `template` | print an authored table's header row |
| `opentargets enrich <spec>` | → `locus_to_gene.csv`, `colocalisations.csv`, `consequences.csv`, and the fine-mapping posterior on `gwas_effects.csv`. Reads only the provisioned `opentargets` snapshot; run `enrich` first, since coordinates come from `resolution.csv` |
| `ld-pairs <dir>` | → `ld_pairs.csv`: r² between each study's `proxy_rsid` and its lead, in the study's own 1000 Genomes superpopulation. Online only; an empty answer is withheld, never written as r² = 0 |
| `clinvar-gkm lookup\|currency` | where ClinVar-GKM's indel witness places one allele (nothing found means not witnessed), and whether a built snapshot is current |
| `fasta index <path>` | writes the `.fai` beside an uncompressed GRCh38 FASTA the host supplies (no lane publishes one), for `enrich --sequence-uri` |

The three sources this server reaches that the enricher does not — Semantic Scholar, arXiv and
Unpaywall — have no CLI equivalent anywhere in the toolchain. Discovery is an app-surface feature;
the enricher's literature tier verifies citations you already have and deliberately does not search.

**Snapshot builders and the cache lanes (dev/publisher surface).** One command group per lane, and
the roster below is what `caches.CACHE_LANES` declares — **ask that rather than this list**, a hand-kept
copy that drifts:
`clinvar`, `clinpgx`, `acmg`, `gnomad`, `cpic`, `pharmvar`, `civic`, `pubmind`, `mane`, `strchive`,
`mitomap`, `alphagenome`, `atlas`, `opentargets`, `clinvar-gkm`, `ipd-imgt-hla` (per host, never published: the curators ask that their data not be mirrored), `gwas-catalog-build` (0.14: one dated GWAS Catalog release, read by `draft-gwas` and `gwas --offline`), `gtex-eqtl` (0.14: the GTEx v8 cis-eQTL snapshot; no row in its `significant` table is not "no eQTL", so read `tested_variants` and `tested_genes` before saying a variant was tested null), `dbsnp-history` (0.11: dbSNP's merged and unsupported rsIDs, read offline by `enrich`), plus `cache` and `upload`.

Three of them are worth knowing about by name:

- **`cache prepare` is the one a deployment wants**, not `cache pull`. `pull` fetches the published
  snapshots and stops, and several lanes are unpublished for recorded reasons, so a machine that only
  pulled has been running with those caches absent and the checks reading them skipping themselves.
  `prepare` pulls what is published and builds the rest, and leaves a present cache alone.
- **`atlas generate` runs once per checkout** and needs the `[atlas]` extra plus the dev group. A
  released wheel carries the bindings already; a source build generates them.
- **`alphagenome build` takes `--input` and has no default URL.** The source artifact sits behind a
  sign-in whose eligibility clause bars classes of holder, so acquiring it is the operator's own act
  and this tier never fetches it. The snapshot built from it is published, so a machine that only
  reads it pulls it instead: `provision_caches(lanes=["alphagenome_avi"])`.

Every pass takes `--strict` / `--best-effort`, and every pass that can degrade takes `--offline`.
`--offline` is the only switch; an explicit `--*-cache` path is the inject-only escape hatch and is
never second-guessed.

## `registry-client`

`version, list, download, import-module, publish, register, namespace-available, claim-namespace,
find-by-hash, amend-changelog, amend-logo, update-module-version`, plus `check`, whose output now
prints an `unreachable` list above any findings — for `frequencies`, `literature` and `acmg` that is
the only place a source outage becomes visible at all.

Reads `REGISTRY_URL`, `REGISTRY_TOKEN`, `REGISTRY_TIMEOUT`. The MCP server reads the same
`REGISTRY_TOKEN` as its **production** fallback, and `REGISTRY_TEST_TOKEN` for the polygon, so an
author already logged in does not have to re-declare either.

**The client has one URL, so which instance it drives is whatever `REGISTRY_URL` points at.** The
CLI cannot tell you which one that is from the URL alone. The MCP tools take `target="test" | "prod"`
rather than a URL, pin `expect_mode` to it, and refuse before spending anything when the instance
disagrees; `mode` is on `/health` and `/api/v1/version`.
`registry_health` shows you the same answer up front. Prefer the tools for anything that publishes.

**What only the tools do:** `registry_yank` / `registry_unyank` (production's delisting, which does
**not** free the content claim), members, profiles, reviews and stars: `registry-client --help` lists
none of them. **What neither does for an author:** the operator commands `registry serve --mode`,
`registry backup`, `registry purge-test-data` — the last of these sweeps `test-`prefixed data by prefix, on the polygon,
and is the operator's job rather than an author's.

`register` and `namespace-available` are wrapped as `registry_register` and
`registry_namespace_available`, so onboarding no longer needs this CLI. The wrapped register also
stores the token it mints into the session and returns the install-id with a warning about what it
is for; the CLI prints both and leaves saving them to you. Use the CLI if you want an account
without a running server, or `--difficulty` control the tool exposes as `difficulty`.

## Environment

Three layers, highest first: the process environment, a `.env` found by walking up from the working
directory, and the user config file (`~/.config/just-module-creator/.env` on Linux, the platform's
config directory elsewhere, or `JMC_CONFIG_FILE`). The server writes only the last, through
`remember_setting`, because it is the one that survives plugin updates and does not depend on which
directory a host starts the server in.

| Variable | For |
|---|---|
| `JUST_DNA_PIPELINES_CACHE_DIR` | base for all three snapshot caches (else a platform cache dir) |
| `JUST_DNA_ENSEMBL_CACHE` / `JUST_DNA_CLINVAR_CACHE` / `JUST_DNA_GNOMAD_CONSTRAINT_CACHE` | override one cache path |
| `NCBI_API_KEY` | tightens PubMed/dbSNP pacing from 1/3 s to 1/10 s |
| `JUST_DNA_CONTACT_EMAIL` | sent to NCBI/Europe PMC as the polite-pool contact; omitted when unset |
| `PHARMVAR_API_KEY` | the PharmVar leg of `pgx`. **Personal under PharmVar's ToS §2 — never bake it into a module, fixture or snapshot.** |

The enricher reads these straight from the process environment, and the server loads all three
layers into it before anything runs, so one saved value reaches both surfaces. A CLI run from a shell
reads its own `.env` only.

## Python, when neither CLI nor tool is enough

`just-dna-format` ships no CLI, so a few things are import-only:

```python
from just_dna_format import alleles, reference, vocab
from just_dna_format.base import derive_variant_key
from just_dna_format.integrity import verify_manifest
from just_dna_format.manifest import read_manifest

reference.authoring_reference()  # what `reference` prints, as a dict
manifest = read_manifest(module_dir / "manifest.json")
verify_manifest(module_dir, manifest, require_marketplace=False)  # raises IntegrityError
alleles.parsimony_reduce({"CAG", "C"})  # the indel reduction
derive_variant_key(rsid, chrom, start, ref, alts=None, build="GRCh38")
vocab.VALID_STATES  # every closed vocabulary, as a frozenset
```

Pass a row's own `build` to `derive_variant_key` whenever the module is not GRCh38 — the default
silently mints GRCh38 identity.

Row models live in `just_dna_format.spec` (`VariantRow`, `StudyRow`), `.pgx`, `.binning`, `.pgs`,
`.frequency`, `.literature`, `.sources`, `.resolution`. `just_dna_format.identity` is unrelated to
variant identity — it holds module naming, versions and canonical ids.
