# Roadmap

Active-only, forward-only. One `## RMn — name` per **open** item. Shipped and
deferred items move to [ROADMAP_HISTORY.md](ROADMAP_HISTORY.md) with their
rationale; nothing is deleted, only relocated.

**An item belongs here only if the work is ours.** A gap whose fix lives in
`just-dna-format` / `-compiler` / `-enricher` / `-registry` is filed upstream as
an `S<n>` and tracked in
[just-dna-format-pending-fixes.md](just-dna-format-pending-fixes.md) as an
`F<n>` — never as a roadmap item, because putting it here says we intend to build
something and invites a workaround where a note was owed. A probe belongs in
[dogfooding.md](dogfooding.md), not here.

---

## RM179 — adopt just-dna-registry 0.40

**State:** superseded by RM180: the registry goes 0.39 -> 0.41 (2026-12-25 03:00 CET) -> 0.42 (2026-12-26 03:00 CET,
format 0.13), and our client moves 0.39 -> 0.42 in one step with RM180. Its work so far is on branch
`adopt-registry-0.41` (`40ca7f7`, pushed: the four new dry-run legs), to merge into RM180's branch. Only the `stale`
lane fix ships alone, in 0.48.53 before 2026-12-25 03:00 CET · **Owner:** lead · **Opened** 2026-12-23, the liaison's handoff (654188517)

0.40.0 is on PyPI since 2026-12-23 04:52 UTC; both instances served 0.39.3 at 05:03. Its note,
[INTEGRATION_0_40.md](https://github.com/dna-seq/just-dna-registry/blob/v0.40.0/docs/INTEGRATION_0_40.md), is the
checklist (D4); the ledger is `docs/adoption/REGISTRY_0_40.md`, ours to write. The liaison's probe of our suite on its
client: 1662 pass, 3 fail, all our own field guards. Owed, hardest first (sorted in `docs/UPSTREAM_REGISTRY.md`):

1. `registry_caches` counts only `present` as held, so a `stale` lane reads as unreachable and `stale_reason` is
   dropped. This breaks us the moment an instance serves 0.40.
2. The dry run reads clean where nothing was asked: `clin_sig_conflicts` without `clin_sig_comparison`; missed quotes
   counted out of `quotes_authored` where the server counts `quotes_found` out of `quotes_checked`;
   `frequencies.unanswered` unread; `missing_pmids` without the DOI-only counts.
3. Parity: four `/check` legs on `registry_check`, `hint_litvar`, `/hint/variant`'s rsID-history fields, ClinVar
   `panel_provenance` / `unjudged_links` on `remote_draft`, `hla_assignment` / `answer_usage`.

## RM182 — a written quote carries the figure its row states

**State:** unattended · **Owner:** just-module-creator/lead · **Opened** 2026-12-23, just-dna-curation's lead (654314917)

`write_provenance_quote` refuses a passage that is not verbatim in the paper or that is its title. It does not ask
whether the passage carries the row's own claim. just-dna-curation measured 10,036 quotes and found that length is no
signal: their shortest quotes are rows of a paper's results table (variant, allele, odds ratio, interval, p-value),
the best witnesses they hold. What separates a witness from a dud is whether the figure the row states (an effect
size, a frequency, a p-value) is printed in the quote. Build: when the row carries such a figure, the tool reports
whether the quote holds it, as three values (found, not found, no figure to look for), and never refuses on it.

## RM181 — a reversed spec records where it came from

**State:** unattended · **Owner:** just-module-creator/lead · **Opened** 2026-12-23, just-dna-curation's lead (654313074)

`reverse_module` says which check records the reverse lost, and nothing about the artifact it came from. just-dna-curation
built `seed/PULL.json` by hand for this, and a night of comparison found 3,705 cells where their own rewrites sat in a
column holding a guideline's words; a recorded origin would have made that a query. Build: the reversed spec's
`logs/authoring.log` (a recognized spec file, so it survives a rebuild, and it publishes) gets one entry naming the
source module, its version and its `content_signature`, never an absolute path. Test: reverse a reference artifact
and read the entry back; a second reverse into the same directory appends, never overwrites.

## RM180 — adopt just-dna 0.13

**State:** planned in 2026-12-26: built and rehearsed before 03:00 CET that day, released right after both
instances report registry 0.42 (the liaison watches `/api/v1/version` and says). Lockstep both ways: a format-0.13
client gets HTTP 409 on guarded calls against a 0.12 server, and a 0.12 client the same against 0.42. Build on
`adopt-0.13` (`9f5f36d`): merge `liaison/preview-registry-0.42` (`49926ba`, PyPI `just-dna-registry>=0.42.0,<0.43`)
and `adopt-registry-0.41` (`40ca7f7`), regenerate the lock, then the guard tests, the dry-run items, `stale_reason`
and four ledgers (compiler 0.13; registry 0.40, 0.41, 0.42) · **Owner:** lead · **Opened** 2026-12-23, the liaison's preview (654169501)

The compiler's note, [at v0.13.0](https://github.com/dna-seq/just-dna-compiler/blob/v0.13.0/docs/INTEGRATION_0_13.md), and the
registry's 0.42 note are the checklists (D4): two ledgers. 0.13.0's `DERIVATION_RECORDS` misses RM601 (fixed for 0.13.1): read
it from the note's "Corrected derivations", not from `needs_rederive`. RM647 part 1 is in 0.13.0, so `lookup_variant(rsid="12332")`
no longer lands on rs332's record once we adopt. Format first: a 0.12 format refuses
every 0.13 `VerificationRecord` (RM560's `drafted_copies`), so a module enriched under 0.13 reaches us unreadable until
we adopt. The liaison's probe: 1661 pass, 1 skip, 4 fail, all ours and all §3 items:
`test_variant_impact_names_an_rsid_only_row_it_never_looked_up_as_ambiguous` and its neighbour (RM630's `unplaced`
replaces our `absent_rsid_only`: take the field and `_absent_rsid_only` out), and two `test_write_quote.py` tests
(RM634 reworded the open-access note: match `citation_not_open_access` on the code). Also owed: the RM616
`GwasClient` stand-in, RM610 `plan_only`, RM611/615 `group_kinds` / `report`, RM612 `verify_lanes`; checks of RM593,
RM562 `repeated_in_batch` and RM640; a `SYMPTOMS.md` entry for each of the four new warning codes.
The release probe (`675d8e9`) adds two fails in `test_old_assembly.py`: our `C282Y` overlap stand-in has only
`id/start/end/alleles`, and RM646 requires `assembly_name`, `source` and `id` on every GRCh37 overlap feature; copy the
shape of the recorded reply `assets/grch37_replies/overlap_19_45411941.json`. Done on main (it holds under 0.12 too).

## RM164 — a module's logo: make one, place it, and update published versions

**State:** unattended: desk #927 answered 2026-12-22, badge (D5; the guide's default moved); the 17 badge drafts sent to the person in five DMs (653972266 to 653972440) for vetting, each production amend waits on their ✅ per module and on the owner's token (Anton's for his ten; just-dna-seq's, eric-mods', ksuha-dna's; this seat holds a test account only); redraws on their notes go through Codex (`data/interim/logos/gen/*/badge.prompt.txt`) · **Owner:** lead · **Opened** 2026-12-21, the person: "Anton also nagged me about report icons ...
Investigate how it was done, take the prompt, replicate here (including updating icons within registry), if calude
has image generation capacities - use that. Codex/gpt has some builtin for this, so for codex plugin use that"

**What -lite's agno pipeline did** (`just-dna-pipelines/src/just_dna_pipelines/agents/module_creator.py`, prompts
`agents/prompts/module_creator.yaml` step 7 and `pi.yaml` step 9): a `generate_logo(module_name, prompt)` tool calls
agno's `NanoBananaTools` (Gemini native image generation, `gemini-nano-banana-3` default, key `GEMINI_API_KEY` /
`GOOGLE_API_KEY`, aspect `1:1`), trims the near-white border with `_autocrop_whitespace` (PIL, tolerance 20, 5 %
padding) and writes `<spec_dir>/logo.png`. The prompt rule: a vivid description matching the module's theme and
colour, the icon filling the frame edge to edge with no whitespace or margins, because it shows as a 48 px thumbnail;
example *"A glowing double helix wrapped around a heart filling the entire frame edge-to-edge, deep purple and teal
gradient, flat vector style, no background whitespace, no margins."* Skip when a logo exists; regenerate only on the
author's ask or a drastic change of topic. On a failure, say so and go on.

**The seam, read from the installed packages:** the compiler ships the first `logo.{jpeg,jpg,png}` in the spec dir
as `manifest.logo` (hashed, outside `artifact.digest`); the registry serves it as `logo_url` and falls back to
`icon` without one; `registry_amend_version(logo_path=...)` replaces a published version's logo with no version bump,
and the registry's upgrade carries the logo forward. Prod, both pages of `GET /modules` on 2026-12-21: 17 of 33
modules carry no logo (`antonkulaga/*` ten, `just-dna-seq/*` three, `ksuha-dna/*` two, `eric-mods` one,
`winternewt/adhd_gwas_loci` one); the 16 that carry one are `just-dna-seq/*`, every one a
~601 x 542 RGBA PNG, the circular badge family `references/logo.md` describes (three looked at), not
-lite's style.

**Hosts:** Claude has no image generation; Codex 0.179 has `image_generation` (stable, on). Whatever is built, the
same skill text goes to both hosts. Constraints: no new `/` command (a guide linked from a router); an existing logo
stays unless the author asks; the image prompt carries the theme only, never an author's name, path or spec text; the
write is logged. Prod amends are the person's: the old logo saved, the list and images shown, amended on their yes;
another namespace's modules need that owner's token.

## RM16 — capture the outrank reason, and write `provenance.json` (absorbs RM14)

**State:** waits until 2027-01-05: whether real `record_override` records that outrank a source exist to ground the grading recommendations on (the RM117 half is settled, below) · **Owner:** just-module-creator/lead

> **Looked at 2026-12-05 (the lead, cluster machine).** *RM117 is settled, and as a refusal.* Upstream closed
> its severity half on 2026-08-21 ("putting a checked verdict under authored control is something nothing else
> in this format does") and shipped the observability half on 2026-08-31 in 0.7.0, recast onto the
> `overrides.csv` overlay rather than `outranks`: `overlay_answer_vindicated` (RM117) and the moved-call note
> (RM151); their `ROADMAP_HISTORY.md § RM117`. So item 3 below is answered for good: a record never downgrades
> a check. Their entry also says `outranks` "is filed for removal at the major" (RM135), and `record_override`
> writes it: whatever moves it is an upstream major, read then. *No corpus yet:* the only real records found on
> this machine are longevity-loci's three (`module/provenance.json`, 2026-11-10), all on `module_spec.yaml`
> with `outranks` empty, so none is an outrank of a source and item 2 still has nothing to ground on.

**Severity:** high · **Status:** **the capture shipped 2026-08-20 (night run); the residue below is open** · **Owner:** agent B · **Opened** 2026-08-20

> **Shipped.** `src/just_module_creator/overrides.py` plus two essentials tools,
> `record_override` and `review_queue`, with 15 tests.
>
> - **`provenance.json` is written in upstream's own shape** — `ProvenanceDoc` / `ProvenanceItem`,
>   recognised by the registry, outside `artifact.digest`. An item already there that is **not** ours is
>   kept and reported, never rewritten.
> - **Per-field, and the schema is per-field too since 0.6.5.** `S52` was answered with
>   `ProvenanceItem.outranks` — `{column: why}`, per column because a row may outrank an archive on
>   `clin_sig` while its `direction` is unjustified, and per *variant* because `Provenance.item_count`
>   is a published number meaning *variants carrying a record*. `record_override` writes it, so the
>   column is legible to a reader who is not us. The marker stays and is not a duplicate of it: it
>   carries the digest binding the record to the cell, which source was disagreed with, when and by
>   whom — none of which upstream's schema holds. Still one item per `(variant_key, field)`, since
>   their `items` list has no uniqueness rule.
> - **Bound by digest to the value it justifies**, so a later edit to the cell makes the record stale by
>   construction rather than carrying an old reason onto a new value.
> - **The move is logged** to `logs/authoring.log`, which is swept up by every compile and published
>   with no opt-out — the surface §2 requires, and it now has its first writer. Nothing absolute-path or
>   credential-shaped goes into it, because it publishes verbatim.
> - **The terminal state is detected** where it can be, offline: `review_queue` reads
>   `clinical_assertions.csv` and reports `resolved` when the archive has caught up — the only evidence
>   in this format that an authored judgement was later vindicated. Everything else is `unknown`, which
>   is **not** agreement, and it says so.
> - **It produces no pass.** A record downgrades nothing and silences nothing.
>
> **What is left, and why each is left:**
>
> 1. **`refresh_sidecar` reading the records.** **Answered 2026-08-20, and the answer was that the
>    question was wrong — see the architecture note directly below.** The capture is keyed by
>    `(variant_key, field)`, which fits `variants.csv` and not a sidecar keyed by gene or by locus.
>    Both docstrings in `refresh.py` state the narrowed reason rather than the old "the log is empty".
> 2. **The grading recommendations** (item 4 below) — skill-side, and they belong with a real corpus of
>    overrides rather than invented ahead of one.
> 3. **Whether a check downgrades a mismatch on the strength of a record.** `S52`'s *field* shipped
>    in 0.6.5; the check half was their `RM117`, **refused 2026-08-21** (see the 2026-12-05 note), for two stated reasons — the pre-emption guard
>    is a convention the code cannot see, and a record is not yet bound to the value it justifies on
>    their side. Nothing here assumes it will land: a record downgrades nothing, silences nothing and
>    passes nothing, which was true before the field existed and is still the design.

### The architecture changed, 2026-08-20 — an overlay, not a wider key

**The owner's call, and it dissolves the residue rather than answering it:** *"editing the derived
schemas, although feasible technically, shouldn't be a preferred way of action; I see an authored
table like 'override masks' that just lies upon any of the derived tables. This separates concern.
Authored stays authored, derived stays derived, no complex logic, no schema bends, no redraft
problem, a whole subgenre of bugs — gone."*

**Why the residue was unanswerable as posed.** RM16 demanded one shared representation because it
treated two different objects as one. The case it was written for — `variants.csv` says Benign,
ClinVar says Pathogenic — is an **authored** cell, and an authored cell survives re-derivation *by
construction*: nothing re-derives a table you wrote, which `check_sidecar` refuses outright. That
case never needed a mask. It needed a **reason**. A mask is only ever needed where a human edits a
**derived** cell — and the right answer there is that they should not, ever.

**What follows.** Derived tables become `f(source, overlay)`. `refresh_sidecar`'s refusal stops being
necessary rather than being satisfied: its "two data points and three explanations" has a third
explanation only because a human may have edited the file, and under an overlay nobody does. So a
difference between two derivations means the source revised, full stop.

**Filed as format-tree `S60`, tracked here as `F57`, and asked of their COMPILER rather than built
here** — the owner's call again: *"large yes, 0.7 yes, yet it's their bread."* The argument that makes
it theirs is that an overlay is **authored input, not a repair**: a compiler reading it does what it
already does with every other authored table, so report-never-repair is not at stake. If each
downstream tool applied its own overlay instead, two consumers compiling one spec directory could
disagree about what the module says and the artifact would stop being a function of the spec.

**`S60` depended on `S51`** (`F41`), and that dependency is discharged: `hints.key_fields` shipped in
0.6.5, so a derived row's merge key is public and an overlay's subject can name one exactly rather than
being derived approximately. Upstream's `RM124` reply names the sharp remaining question, and it is one
only `RM115` could expose — `(table, subject, field)` cannot key `resolution.csv`, whose published rule
is `subject`: one rsID legitimately resolves to several loci, so the subject alone does not identify a
row.

**What this repo does meanwhile: nothing new.** `record_override` and `review_queue` stay exactly as
shipped, narrowed in purpose to the **authored** cell that outranks a source, which is the job
`provenance.json` reads like it was designed for. We deliberately do **not** invent an
`overrides.csv` in the spec directory — absent from `specfiles.RECOGNIZED_SPEC_FILES`, so a
server-side rebuild would drop it silently, the way `licensing.csv` was lost before registry 0.16.2.

---

**Supersedes RM14** (*"`provenance.json` is recognised by the registry and by nothing here"*), which
was the same gap seen from the wrong end. RM14 read as a tidiness item — a recognised file nothing
touches. It is actually the missing half of the counterstance.

### Why this is high rather than low

§2 now says we may write and revise, and that **the agent needs a discriminator** for when editing
against a source is right. The hazard is not vacuity, it is that **the source lags the edge**: a
retraction, a refuting meta-analysis, a reclassification ClinVar has not absorbed. So an override may
be the module being *more* current than the archive — and today **nothing records that judgement
anywhere.** The value changes, the cross-check warns, and no one can tell a considered outrank from a
careless overwrite.

**Outranking cannot be formalized and should not be.** An evidence-grading pyramid exists, but which of
a retraction, a meta-analysis and a single larger cohort outranks an archive call is a natural-language
judgement — *"only a natlang agent can really judge here (human or ai or a tandem)"*. So the instrument
is **a set of recommendations plus a freeform record**, not a vocabulary.

### The substrate exists upstream and is unused

`just_dna_format.manifest.ProvenanceItem` already carries `variant_key`, `rationale` (*"Why this
annotation was made"*), `reviewer_verdict`, `confidence` and `human_reviewed`, under a header with
`generator`, `model` (*"Model id, if AI-authored"*) and `agent_version`. It is explicitly AI-aware, it
is in the registry's `RECOGNIZED_SPEC_FILES` so it survives a rebuild, and it is hashed like a log and
kept out of `artifact.digest` — so writing one costs no identity.

**Nothing reads it.** `compiler._collect_provenance` validates, copies, hashes and returns a summary;
from the items it takes `len(doc.items)` and no field. Verified by grep across `compiler/src` and
`enricher/src`: two hits, the import and one `model_validate_json`.

### Ours to build

1. ~~**Write `provenance.json`** in upstream's existing shape.~~ **Done** — `record_override`.
2. **Capture the outrank reason at the moment of the override** — when an agent or author changes a
   checked value against what a source says, the reason is recorded then, not reconstructed later.
3. **Log the move** into the `logs/` subtree as well, per §2 part 2: every authoring move that goes
   through a tool gets logged, and a move made by hand should be routed through a skill so it is.
4. **Ship the recommendations** — the grading guidance an agent weighs a source against. Skill-side.

### Not ours

Whether a **check changes severity** on the presence of a record — the *"mismatch + outrank reason →
INFO on the field rather than WARNING"* shape — is a contract question and is filed as format-tree
**`S52`**. Do not implement a severity change here; we do not own their check. Build the capture
regardless, because a record read by humans only is still better than a changed value with no record.

### Known open question, inherited from S52

`rationale` is **one string per `variant_key`** and an outrank is naturally **per field** — a row may
outrank ClinVar on `clin_sig` while its `direction` is ordinary. Three shapes are on the table upstream
(a per-field map, a `field` on the item, or accepting row-level bluntness) and we asked them to pick,
since it is their document. **Do not design our writer around a guess** — write what today's schema
allows, and keep the capture's internal representation per-field so it can be emitted either way.

### The two pathways — this is the discriminator's specification

Both start identically. **They diverge only afterwards, which is why no check can tell them apart at
the moment of the mismatch:**

```
1  hallucination, or an author's stale knowledge
     -> erroneously authored item -> check -> MISMATCH -> WARN
     -> the agent sees the flag and corrects the item          <- the warning did its job

2  the module is right and the archive is stale
     -> item corrected -> check -> MISMATCH -> WARN
     -> reasoning provided -> no longer warns on this row
     -> the edit is preserved as a MASK across re-revisions
     -> eventually the source catches up and the mismatch disappears
```

**Three requirements fall out, and all three are ours:**

- **The record is a response to a warning, never a filter filed ahead of one.** An author must not be
  able to mark a row outranked *before* the mismatch is reported, or pathway 1 loses the only signal
  that catches it. So the capture point is "an agent or author is reacting to a reported mismatch", not
  "an author is editing a cell".
- **The edit must survive re-revision as a mask.** *"Such edits are the highest value manual overrides,
  so we need to tread around them carefully."* This is the **same mask** the sidecar-refresh work
  captures — an outranking edit is precisely the hand-curated row a delete-and-re-derive would discard.
  The two must share one representation rather than growing two.
- **Detect the terminal state.** Pathway 2 ends with the source catching up. **An outrank whose mismatch
  has since resolved is an outrank that turned out to be right** — a trust signal available nowhere else,
  and free, because the check already runs every compile. A resolved record is retirable; one standing
  across several source releases is worth aging, because it is either a genuine standing disagreement or
  a stale correction nobody revisited, and a human decides which. And a record whose authored value has
  changed *again* is stale by construction — the same shape as the attestation binding, so it probably
  wants to be hash-bound to the value it justifies.

**What none of this may do is produce a pass.** "No longer warns" means downgraded and still visible.
A row where the module and the archive disagree stays interesting forever; the record says who decided
and why, it does not make the disagreement go away.

### Standing visibility, and the re-review queue it feeds

**An outranked row is never silent — warn or info, always highlighted.** The reason is time, not
policy: *"easy to forget as time passes."* The person who wrote the justification understood it; six
months and two source releases later, nobody remembers whether the retraction that motivated it was
itself superseded. A row that stopped reporting is a row nobody will revisit, and the module keeps
asserting a judgement no living person is standing behind.

**So the outranked rows are the FIRST candidates for a re-review**, and that is a concrete deliverable
rather than a sentiment. A review pass (`module-revise`'s review kind) currently has **no priority
list** — a reviewer opens a module and picks somewhere to start. The outrank records are that list, and
they are ranked by construction: a record standing across the most source releases without resolving is
the one most likely to be stale, and a resolved one can be retired on sight.

This is where the pieces meet: the capture (this item) produces the queue, `module-revise` consumes it
as the review pass's starting point, and the terminal-state detection above is what keeps the queue from
growing without bound.

### Done when

A tool writes `provenance.json`; an override through any tool of ours captures its reason **in response
to a reported mismatch** and logs the move; the capture shares one mask representation with the
sidecar-refresh work; a resolved outrank is detected and reported as retirable; the skills carry the
grading recommendations; and `S52`'s answer decides whether a severity change follows upstream.

## RM24 — a third-party client cannot be paced by our gate

**State:** waits until 2027-01-05: whether a borrowed client is still on the path; the upstream ask needs the person's yes first · **Owner:** just-module-creator/lead

**Severity:** low · **Status: DEFERRED 2026-08-20** — owner's call, and it stays here rather than
moving to history because nothing was decided about the substance, only about the timing. Do not open
the upstream issue without asking again. · **Owner:** unassigned · **Opened** 2026-08-20

Falls out of `RM23` and is worth its own line because it survives whichever shape that takes.

**Never open a socket outside `net.py`** exists so pacing, User-Agent and the shared NCBI budget
cannot drift between clients. A borrowed client that calls `requests` internally does not pass
through `ServiceGate`, so its requests are unpaced by us however well-behaved they are on their own
terms. Their own documented mitigations are per-source and ad hoc — Semantic Scholar wants a key,
CORE backs off exponentially, OpenAIRE retries three times — where ours is one gate with one policy.

**Three ways out, and the first is what to try:** an injectable client or session parameter on their
side, which is the ask to make of them and costs them little; routing the sources we care about
through our own thin clients and taking only the ones we do not pace; or accepting the drift
explicitly and saying so where an operator reads it, rather than letting the `net.py` rule quietly
become untrue.

**What must not happen is the silent version** — the rule in `CLAUDE.md` §2 stating that every
outbound request goes through a `ServiceGate`, while some of them do not.

---

## RM25 — nothing reads a log before it is published, and the catalog is immutable

**State:** waits until 2027-01-05: a second real transcript to calibrate `review_logs` against · **Owner:** just-module-creator/lead

> **Looked at 2026-12-05 (the lead, cluster machine).** No second transcript yet: the one authoring log in a
> sibling module repo on this machine (longevity-loci's `module/logs/authoring.log`) holds three
> `record_override` lines, not a transcript. Asked again in a month.

**Severity:** medium · **Status: SHIPPED 2026-08-20** — `logscan.py`, the `review_logs` tool, and a
warning inside `registry_publish`. Kept open until the calibration has met a second real transcript;
one is not a corpus. · **Owner:** unassigned · **Opened** 2026-08-20

> **Shipped, and calibrated against real data in both directions rather than against invented logs:**
>
> - **True negative.** `assets/logs/quote-remediation.log` — a real log that really travelled to two
>   polygon rehearsals — returns **zero** findings. That was the requirement this entry set, and a
>   test asserts it, because a check that flags an honest run log teaches everyone to ignore it.
> - **True positive.** A real submitted bundle's transcript (`chd_depression_v1.zip`, 450 KB) returns
>   **16** findings: three absolute paths of the shape `/tmp/module_spec_szu7uiko`, and thirteen
>   lines up to **8304 characters** — the embedded-system-prompt signature. The clean fixture tops out
>   at 92 characters, so the threshold sits far from both and neither is a close call.
> - **The measured false positive was designed out.** The fixture contains *"every rsID token"*, so
>   credential detection is on **shape** — a name, an assignment and a value of real length — never on
>   a wordlist.
> - **It reports and never strips**, and it never refuses a publish. The `registry_publish` note
>   fires at the one moment the decision can still be made, which is what makes it a check rather
>   than the advice the dossier already carried and that changed nothing.
> - **A finding never reprints the whole line.** This output is read by an agent whose transcript is
>   itself retained, so echoing a credential in full would copy it somewhere new.
>
> **What is deliberately not built:** a secret scanner. The question stays *would the author be
> surprised to see this in the catalog?*

`_collect_logs` runs on **every** compile with no flag and no opt-out: any `*.log` in a spec
directory is copied into the artifact, hashed into the manifest, and uploaded on publish
(`gather_spec_files` skips only `.parquet`, `manifest.json` and `WHERE-THIS-CAME-FROM.md`). Our own
`logs.md` dossier states the consequence and then states the gap in the same breath — *"read a log
before you publish it — no tool will read it for you"* — and `grep` confirms nothing in
`tools/registry.py` looks at `logs/` before sending.

**The exposure is unrealized, and that is the point of filing now rather than later.** Measured:
**zero** of the 16 published versions across the 5 production modules carry a log entry, the polygon
carries none from anyone else, and none of the 16 reference examples ships a `.log`. Meanwhile the
registry operator's `data/input/` holds real agent transcripts — gitignored, untracked, never
published — that contain the full Agno team system prompt, every member model id, and upload paths
like `data/agent_uploads/40246_2025_Article_772.pdf`. **A published version is immutable**, so the
first time somebody drops one of those into a spec directory the catalog keeps it, and `yank` delists
without removing.

**We are the layer that should catch it**, by the workflow-versus-contract line in §11: what gets
*swept up* is the format's business and is correct as designed — the whole point of `logs/` is that
it accumulates across versions and travels. What is missing is an authoring-time read, and authoring
is ours.

**The shape, and it is small:** a pre-publish pass over `logs/**.log` reporting size, and flagging
what nobody means to publish — an absolute path, an `Authorization`/`Bearer`/`api_key`-shaped string,
a home directory, a system-prompt-sized block. **Report, never strip.** A log is a provenance record
and silently editing one is the opposite of what it exists for; the author decides whether to delete
it, and they cannot decide about a file nobody showed them.

**A worked example of the good case exists in this repo** and should be the fixture:
`data/interim/rm15_remediation/*/logs/quote-remediation.log`, which travelled to two polygon
rehearsals. 73 lines, no paths, no credentials, and an honest header — *"who: claude-opus-5,
unattended … human_confirmation: none — no human read any of these articles in this run"*. That is
what a published log should look like, and a check that flagged it would be a check with a false
positive, which is the calibration.

**Do not generalise it into a secret scanner.** The question is narrow: *would the author be
surprised to see this in the catalog?*

## RM32 — an author's answers reach the ledger, in words they approved

**State:** unattended, slices 1 and 3 and the report half of 2 on main (2026-11-18); left: a live run on each host (needs a person at a session), and Codex's question tool once its hook payload is measured · **Owner:** just-module-creator/lead · **Opened** 2026-11-18

RM31 left this open (`ROADMAP_HISTORY.md`, RM31; `DESIGN-traceability.md` §4.3 and decision 4). The agent
asks the author through the host's question tool, and nothing records that a question was answered, so
`trace_module` cannot tell an author's decision recorded with `record_decision(basis="author")` from one
never recorded. Decision 4 bounds it: nothing about the author is written that they have not seen, and
`logs/` publishes, so the raw question and answer never reach the module.

Slices, each safe to release on its own:

1. The hook records that a question was answered, with no text in it, and the count stays with the
   session, since a question names no module. A test proves no answer text or option label reaches
   `logs/trace/`, run with the exclusion disabled first.
2. `trace_module` reports answered questions beside recorded `basis="author"` decisions, as a gap to
   look at, never as evidence against a row.
3. The approval step: where the author sees the paraphrase before it is written. Elicitation from inside
   a tool where both hosts support it, else the agent's own question; the choice is recorded with its
   reversal.

Codex: whether it has a question tool and what its hook calls it is measured before any matcher is written;
none means an abstention written into the design. A live run needs a person at a session; until then the
item reads "built and tested against a recorded payload", never done.
