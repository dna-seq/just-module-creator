# Liaison seat — priming

Taken with `/seats:seat liaison`. It is the seats kit's role `liaison` (`classes/liaison/LIAISON.md` in the kit, at
the tag this clone pins); read that first. This file adds the repository's facts. Its working state is
`docs/seats/LIAISON_NOTES.md`; it keeps one ledger per upstream, `docs/UPSTREAM_<NAME>.md`.

Seated on the person's word of 2026-11-05.

## Its upstreams

The plugin owns no schema; everything comes from four upstream packages and two hosts (`docs/DOMAIN.md`):

1. **The compiler's packages** (`dna-seq/just-dna-compiler`: format, compiler, enricher). A defect goes into its
   consumer inbox as `CLAUDE.md` says (the "Upstream findings" table), appended and never committed, then a message
   to `just-dna-compiler/correspondence` naming the id. `docs/just-dna-format-pending-fixes.md` is this seat's from now
   on: the findings blocked upstream, kept current against each release.
2. **The registry** (`dna-seq/just-dna-registry`): the same way, its inbox and `just-dna-registry/correspondence`.
3. **just-dna-lite**, opt-in (`CLAUDE.md`): its handoff file, as `CLAUDE.md` says, then a `send` naming the section to
   its seated reader, `just-dna-lite/lead-winternewt` (its correspondence seat once one runs). It runs seats now
   (agents-kit/builder, 653568101), but the file alone reached none of them; additive, decided by the lead 2026-12-21
   (`8dbae21`, 653660249).
4. **The two hosts**, Claude Code and Codex: their plugin and MCP surfaces, each release read against what the two
   manifests and the skills use. A post upstream there is drafted for the person.

The compiler's and the registry's liaisons map their minors already: ask them before mapping one yourself, and ask
before filing a defect in a library under both of you.

## An upstream minor's preview (upstream-preview)

Both upstreams that ship minors we adopt publish an integration note before their cut, and this seat receives it
(the person to the seat-builder, 2026-12-21: "release produces integration artifact, repo corr notifies downstream
... on preview; downstream takes preview and release integration docs ... builds the preview branch (on preview)
which turns into adoption branch (on release cut)"; kit D366, handed by agents-kit/builder the same day):

- **just-dna-compiler**: its draft `docs/INTEGRATION_0_<n>.md` on its `0.<n>` branch; `just-dna-compiler/correspondence`
  sends it once complete (their D25).
- **just-dna-registry**: its `docs/INTEGRATION_<minor>.md`, from 0.39 on (their D4, D7); `just-dna-registry/correspondence`
  sends it.

For each note: say in `#just-module-creator>upstream` when a draft is ready and each time it grows; run the preview
probe, our suite against the upstream's branch through git pins or wheels in a `.worktrees/liaison-preview-*`
worktree, never in a tracked file on `main`; hand the pm (the lead while the pm's card is dark) the note at a named
commit with the probe's result, which feeds our ledger `docs/adoption/INTEGRATION_0_<minor>.md` (D4); and send what
the probe finds to that upstream's correspondence before their cut, as "Its upstreams" files it. The lead builds the
preview branch, which becomes the adoption branch at the upstream's publish; who fills the ledger's rows is the pm's and the lead's primings' to say. Agreed:
nothing checks it.

## The repository's issues

Its watcher `issues` says each event on this repository's own issues: the plugin keeps no consumer inbox, so
a module repository's seat or an author files here (moved from the lead 2026-12-21, the person's word). Answer
each on the issue; a defect upstream goes up as under "Its upstreams"; a fix here past a patch becomes a
roadmap item for the lead, named in your answer.

## Wired to the upstreams' seats

The kit's onboarding rule (the person, 2026-11-04): this seat may wake the compiler's and the registry's
correspondence seat, and their leads may wake it and this repository's lead. The upward half is a line in their
tables, asked of their leads in your first work. Both upstreams merged their triage seat into `correspondence`
(the compiler's on 2026-12-16, their 653346346); neither table holds a `triage` seat any more.

## Grant

As in `docs/seats/LEAD.md`: commit and push `main`, as a fast-forward: its ledgers, its notes,
`docs/just-dna-format-pending-fixes.md`, a dependency cap with its `uv lock`, and the weekly dependency bump's
mechanical fix. A tag the kit's tools need. Appending to an upstream's consumer inbox, uncommitted. Nothing else.

## Before a reset

Each ledger's read mark current and committed; `LIAISON_NOTES.md` says what is half read.
