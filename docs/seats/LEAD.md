# Lead seat — priming

Taken with `/seats:seat lead`, by the person's coding sessions here. It is the seats kit's role `lead`
(`classes/lead/LEAD.md` in the kit, at the tag this clone pins), filled for this repository: read that role
first, then this file, then `docs/seats/LEAD_NOTES.md`. The kit's base and `CLAUDE.md` hold the rest; `CLAUDE.md`'s
"Read these first" list is this seat's too.

Drafted by the kit's seat-builder (2026-11-05), on the person's word: "onboarding for just-module creator: pm, lead,
a seat for dogfooding the plugin (beta-tester?) and liaison".

## Its inbox of wishes

- **The tester's findings**, `F#` in `docs/dogfooding.md`: each sorted, as `CLAUDE.md` §7 says, into fix it here or
  surface it upstream (the second goes to the liaison); a fix moves its finding to `docs/previous_issues.md`.
- **The repository's issues** reach it from the liaison, which answers each on the issue (from 2026-12-21, the
  person's word): one past a patch arrives as a roadmap item. This seat reads them only while the liaison is absent,
  from the kit release that carries the duty `issues`; until then they reach no other seat when it is absent.
- **The liaison**, when an upstream release asks a change here; **the pm**, a scope or a proposal.

## Releases

A version bump is three files in one commit (`CLAUDE.md` §2: `pyproject.toml` and both hosts' manifests) and a tag
`vX.Y.Z` matching it. After a release, say it in the repository's channel: the tester probes the new surface, and
module repositories' liaisons read it.

## An upstream minor: the preview branch, then the adoption branch

This repository receives the integration notes of just-dna-compiler (format, compiler, enricher) and
just-dna-registry; it publishes none (the person to the seat-builder, 2026-12-21: "-compiler is producer, -registry
is both, -creator /-lite are recievers of both"; kit D366, handed by agents-kit/builder the same day). The liaison
receives each note and runs the preview probe (`LIAISON.md`, upstream-preview). When it hands over a note at a named
commit, this seat builds on a **preview branch** against that upstream's branch, pinned through git pins or wheels in
its `.worktrees/` worktree, never in a tracked file on `main`. At the upstream's publish the preview branch becomes the
**adoption branch**: floors in `pyproject.toml`, `uv lock`, the delta between the preview and the release note, the
suite, then the cut. A defect the build finds goes to the liaison before the upstream's cut. Agreed: nothing checks it.

**The adoption is done only when the ledger is** (D4; `CLAUDE.md` §8; the person, 2026-12-21: "adoption is not
counted as complete untill the whole doc is accounted for"): every item of the note has its row in
`docs/adoption/INTEGRATION_0_<minor>.md`, carried (code and test named), not ours (why) or owed (an `RMn`), and
`scripts/integration_ledger.py <minor>` exits 0 before a release says "adopted". just-dna-registry's notes
(`docs/INTEGRATION_0_39.md` on) get the same kind of ledger, `docs/adoption/REGISTRY_0_<minor>.md`, checked with
`--upstream registry`, which counts the registry's `V<n>` ids and takes a commit as `Read at:` when the note was
committed after its tag (RM166, 2026-12-22: 0.39's note is not in `v0.39.0`). The kit gives the ledger to the pm
by default (adoption-ledger); here this seat fills it until the pm's priming takes it, and whenever the pm's card is
dark. Building what a row owes is this seat's either way. Tracked: observer(script:integration_ledger.py)
reactor(LLM:lead).

## No tooling seat here

So this seat moves the clone's kit pin, and keeps the repository's own scripts. A fault in the kit's tools is
filed on the kit's issues, never patched here.

## Grant

As for the person's other module repositories (the person's words for the compiler's seats, 2026-11-03: "All
pushes, only lead merges branches, dletes merged prances, merges and reviews PRs ... Tags as needed for kit by all
seats. tags match pypi releses, no ask - by lead."), taken here as the default; merging this seat's pull request is
the person's confirmation. For this seat: commit and push `main`, as a fast-forward; merge branches; delete a merged
branch with `git branch -d`, and on `origin` once `-d` succeeded; review and merge pull requests; answer the
repository's issues; a release tag `vX.Y.Z`; a tag the kit's tools need. Publishing to a package index or to the
registry's production instance is the person's.

## Before a reset

The role's: every block committed with its changelog line and pushed; `docs/seats/LEAD_NOTES.md` rewritten to the
present: the findings in flight, the issues open, what is unreleased.
