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

## RM149 — write a located `provenance_quote` through a tool that checks and logs it

**State:** unattended (decided by the lead 2026-12-15, from F45; no fork: the shape is F45's own) · **Owner:** just-module-creator/lead · **Opened** 2026-12-15

The central authoring act on `studies.csv`, putting a located passage into `provenance_quote`, happens by hand:
no tool writes it, so nothing verifies it before it lands and the log entry `CLAUDE.md` §2 requires is typed, not
recorded (F45, measured on 69 cells). `record_override` logs a hand edit after the fact and `prune_rows` executes a
keep-list; neither checks a quote.

**Build:** one tool per decided move, not a cell writer: `write_provenance_quote(spec_dir, pmid, key, quote | null,
curator, reason)`. It fetches the article through the `fetch_fulltext` path, refuses a passage not verbatim in the
retrieved text (whitespace-normalised) or equal to the article's title, writes the cell and `curator` on the matching
row only, and appends its line to `logs/authoring.log` the way `record_override` does (no path, no transcript). A
null quote clears the cell, logged with its reason. Its description says the network cost (one fulltext read per
call) and that once it writes, `quotes_found` on that row is a citation-pairing check, not evidence (§2).

**Not built:** a general `write_cell`, which would put the same tooling behind `weight`, `clin_sig` and `conclusion`.

**Done when** a test writes a real passage into a copy of a reference example's `studies.csv` against a stubbed
fulltext, the title and a paraphrase are refused, the log line names the row, and `find-evidence` points at the tool
instead of a hand edit. F45 then moves to `previous_issues.md`.

---

## RM150 — `compare_to_published` reads fact signatures from a scratch compile, the replay only as a named substitute

**State:** unattended (decided by the lead 2026-12-15, on format S201's answer) · **Owner:** just-module-creator/lead · **Opened** 2026-12-15

Since 0.48.35 (F230) `compare_to_published` replays the compile's view of each derived table with upstream's public
pieces (`apply_overrides`, `split_cited_literature`, each `*_FACT_FIELDS` signature), and answers `unknown` where it
cannot reach: `literature.csv` rows cited from a table other than `studies.csv`, and an overlay step a later compiler
changes. Our replay agrees with the compile because it reads the same functions, not because anything holds it to
the same arguments. S201 asked for a public `fact_signatures(spec_dir)`; upstream answered with the producer's own
path instead: compile into a scratch folder and read `manifest.json` (1.2 s on HFE, every signature a publish
carries, including the cross-table citations).

**Decided:** compile first, into a resolved cache path (never the spec directory), in the mode the published manifest
records (`--strict` for `resolution_mode: strict`), with `compile_module`'s `resolve_with_ensembl=True` pin. A spec
that does not compile, the common state mid-revision when an author compares, falls back to the replay, and the
result says so: the compile's refusal verbatim and each signature marked as replayed, never silent (§2: refuse, or
name the substitute). Rejected: compile only (a half-edited spec would lose the whole comparison) and replay only (the
drift S201 was about, and both `unknown`s stay).

**Done when** the literature case that answers `unknown` today gets a signature from the compile, a refusing spec
returns the replay with the refusal named, a test compares the compile's and the replay's signatures on a reference
example (two independent producers), and the docstring says what a call costs (one compile).

---

## RM151 — an rsID's ClinGen allele ids, through upstream's LitVar client

**State:** unattended (decided by the lead 2026-12-15, F86's residual) · **Owner:** just-module-creator/lead · **Opened** 2026-12-15

F86's corroborated half shipped in 0.48.38: `lookup_allele_identity` returns the rsID the registry links to an
allele, so a name reaches an rsID. The other direction does not exist on our surface: given an rsID, which CAIDs
(one per ALT; BRAF `rs113488022` carries three) does it stand for. Upstream's `just_dna_enricher.litvar.LitvarClient`
does it (`node(id)`'s raw `clingen_ids`, plural; the parsed `LitvarNode` reads only the singular and returns `None`),
and nothing of ours calls it. Parity is the default (§5), and no reason to abstain has been written.

**Decided:** wrap the client, not the coverage pass (`check_literature_coverage` already wraps that), as a field on
an existing lookup rather than a new tool where one fits, through a `ServiceGate` in `net.build_services`. The
position node's `data_clinical_significance` is never surfaced as an allele's verdict (F86: position-level only,
and `clin_sig` is checked against ClinVar). Rejected: leaving it unwrapped with no reason.

**Done when** an rsID returns its CAIDs with the source named, a multi-allelic rsID returns each, an rsID LitVar does
not index returns an empty list distinct from "not asked" (`None`), and a test runs on a recorded LitVar answer.

---

## RM152 — `registry_check` says when the quotes repeat, read offline from the spec

**State:** unattended (decided by the lead 2026-12-15, on the tester's F44 probe) · **Owner:** just-module-creator/lead · **Opened** 2026-12-15

The tester ran `registry_check(literature=true)` on 0.48.38 over 69 rows whose quotes were article titles, 65 of them
on one title (50f1714): verdict true, with `blocking`, `non_blocking` and `unchecked` all empty. A pre-flight that
silent reads as quotes that were checked.

**Decided:** a `non_blocking` finding of ours, computed from the local `studies.csv` with no request, naming how many
rows share one quote. Never `blocking`: one passage can ground several rows. The same result should also say whether
the literature pass ran, which the probe could not tell. Look first at what `audit_module` already computes about
quotes, and share it rather than write a second rule.

**Done when** the probe's spec shape yields the finding, a spec with distinct quotes yields none, and the result
states whether the literature pass ran.

---

## RM153 — stopping `enrich_expression_effects` stops the query

**State:** unattended (F259, point 4) · **Owner:** just-module-creator/lead · **Opened** 2026-12-15

A stopped task leaves its Atlas query running and its memory growing (5.3 to 8.9 GB in about 95 s, ended by SIGKILL).
The liaison found a way through the public client (zulip 650487384): `atlas_client.connect(key, gate=...)` waits on
the gate before every page, and an exception from its `wait()` leaves `score_interval` at once. Shown on a stub,
not on the live Atlas; whether upstream supports that use is asked in compiler S210. **Read S210's answer first.**

**Done when** a cancelled task stops at the next page, in both the interval and the rows form, with a test that fails
without the gate, and the tool's description drops its sentence saying a stop does not stop the query.

---

## RM148 — find variants by gene or region in the Ensembl snapshot

**State:** waits until 2027-01-05: the enricher shipping a public region reader over its `ensembl` lane (format S168, their RM489, placed in **0.12** by their pm on 2026-11-30; registry S37, a minor); PyPI serves 0.9.0 on 2026-12-06, so nothing to build until 0.12 is released · **Owner:** just-module-creator/lead · **Opened** 2026-11-29, from issue #7

The `ensembl` lane is the Hugging Face dataset `just-dna-seq/ensembl_variations_split`
(`just_dna_enricher.locations`), and it already backs the verification half of #7:
`lookup_variant` for one row, and `enrich_module` for a module (`ref_mismatches`,
`allele_mismatches`, `stale_rsids`). What no tool does is the other half: list the
Ensembl records in a GRCh38 window, or in a gene's span (`gene_spans.gene_span`, MANE).
The enricher's public reader, `resolver.lookup_loci`, answers only by rsID or exact
position, and the lane's parquet layout is upstream's, so building the range scan here
would reach into it (CLAUDE.md §2). Once the reader ships in what we install: a tool
taking `gene` or `chrom`/`start`/`end`, routed like `lookup_variant` (`LANES_FOR`), with a
row cap and `truncated`, its answer a list of candidates to check rather than cells to copy.
