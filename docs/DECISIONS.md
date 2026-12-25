# Decisions

The calls settled with the maintainer, one section each, `## Dn — the call (date)`, newest last: what
was decided, why, and the alternative it rejected. A call is never edited after the fact; a later one
that changes it says which it amends.

## D1 — A standing post is deleted and reposted, not edited in place (2026-12-05)

For the topics that hold one up-to-date post (`state`, and `benchmark` where a repository keeps one), a refresh
deletes the old post and posts the new one, so it shows as unread; an edit in place never does. The person, in the
kron-dna topic (Zulip 647383256), to every lead: "Maybe you delete and repost instead? ... instruct other leads to do
it with state and benchmark channels where we care only about one up to date post". The kit's wish for it is
winternewt/agent-seat-blueprints#729. **Rejected:** keeping one post and editing it in place, which this lead did for
`#just-module-creator>state` until then. A small correction may still be an edit. Recorded late, from the lead's
transcript, by the D267 backfill (2026-12-20).

## D2 — This repository's lead seat runs on the cluster machine (2026-11-29)

The lead seat is held on the cluster machine, where the curation and -lite seats that use this plugin also run. The
person, while the seats were being set up there, said the lead seat must be run on the cluster machine, naming it. **Rejected:** the lead
running only on the other machine, where it had run until then. Whether that second instance stops is open on the
desk (antonkulaga/desk#109); until it is answered, both run. Recorded late, from the lead's transcript, by the D267
backfill (2026-12-20).

## D3 — The tester runs the benchmark rounds, on the previous round's model (2026-11-19)

The authoring benchmark's rounds are run by the tester seat, not by a separate runner seat, and on the same model as
the round before, so a change in the score can be read as drift in the plugin rather than in the model. The person,
asked in this repository's chat whether a runner seat or the tester should run them: "ok, tester, same model for
reproducibility/tracking of drift". **Rejected:** a separate runner seat for the benchmark. Recorded late, from the
seat-builder's forward of the person's words (Zulip 653353108), by the D267 backfill (2026-12-20).

## D4 — An upstream minor is adopted only when its integration doc is accounted for whole (2026-12-21)

Adopting a just-dna minor is complete only when every item of upstream's `docs/INTEGRATION_0_<minor>.md` has a row
in our ledger (`docs/adoption/`), our references match upstream's schemas, and our router skills lead to the new
features. The person, in the lead's session, after the 0.12 adoption had shipped its skills without a route to
0.12's model modules: "Integration docs are your go-to item when updating this library, adoption is not counted as complete untill the whole doc is accounted for, references match upstream schemes and routers cover the new features." And: "Update your prompts, retro-check previous ones downto 0.8, backlog and build all
the missing parts". **Rejected:** adoption as the floor bump plus a sweep of new authored fields (CLAUDE.md §11's
earlier "a floor bump is not adoption" rule), which let a whole new kind of module, HIrisPlex's `model_terms.csv`
with `meta.csv`, ship reachable only from its own dossier.


## D5 — Module logos take the catalog's badge style (2026-12-22)

A logo the plugin helps draw is the badge the 16 `just-dna-seq/*` logos in the production catalog share: a ring in
the module's colour, a small rainbow-helix medallion breaking it at the top right, one illustration in the upper half
and the title in the lower, transparent outside the ring, 10:9. The person, on desk
[#927](https://github.com/fogbank-isles/desk/issues/927): "A: 1 Send all drafts to my zulip in batches of 4, I vet
them". Why: one family across the catalog, visible to everyone who browses it; the ring and colour still tell modules
apart at 28 px. Accepted cost: the title cannot be read at the size just-dna-lite's report shows it. **Rejected:**
just-dna-lite's edge-to-edge illustration with no words (the guide's default since 2026-12-21, kept for an author who
asks for it), which would have shown the catalog two families side by side; and both by place, which needs a second
image field upstream. Production logos still change only on the person's yes per module, and with each owner's
token.

## D6 — Upstream pins follow the contract: one format minor, any patch; the registry client uncapped (2026-12-23)

`just-dna-format`, `just-dna-compiler` and `just-dna-enricher` are pinned to exactly one 0.x minor, any patch
(`>=0.13.0,<0.14`, the same as `~=0.13.0`), all three on the same minor. `just-dna-registry` gets a floor and no
ceiling. The person, reading the 0.48.54 pins: "why strict caps to patch? Contract compatibility is between minor
versions, should be =~ current minor." Why: a registry refuses a client on another format 0.x minor in either
direction, so the format minor is the contract; the registry client's own minor is not, and every registry release
floors its own format, so a registry on another format minor cannot resolve beside our three pins anyway. A ceiling
on it only refused registry patches and minors on the same format until we cut a release. `<0.43` came in with the
0.42 preview (`49926bab`) and shipped in 0.48.54 and 0.48.55. **Rejected:** keeping the registry capped at its minor,
which buys nothing the format pin does not already hold. `tests/test_dependency_pins.py` holds both halves.

## D7 — Pins stay one format minor wide; no even-to-odd range (2026-12-24)

D6 stands as written: `just-dna-format`, `just-dna-compiler` and `just-dna-enricher` stay pinned to one 0.x minor
(`>=0.13.0,<0.14`), the registry floored and uncapped. The person had asked for a clamp "between even minors as a
general rule. Odd minors are mostly fixes builds", which we filed upstream as compiler S258 and registry S47. Answered
on [desk #972](https://github.com/fogbank-isles/desk/issues/972) as option 2 ("A: 2"), and to this seat the same
day: "Ok, analysis shows clamping should be as it were. Between two minors." Why: an odd minor may move the contract
(0.13 added a `VerificationRecord` field a 0.12 reader refuses), and the registry refuses a client on another minor,
so an even-to-odd range would install a pair the registry turns away. **Rejected:** contract-stable odd minors with
a CI check (option 1), which defers upstream's minor-sized fixes a release; and readers tolerating the next odd
minor (option 3), which loses the strict guard against a misspelled field and could cover 0.14 with 0.15 at the
earliest. Cost accepted: at each minor, odd ones included, a window where registry and clients refuse each other
until both move, and a release of ours each time. Registry S47 (widen `contract_compatible` to the pair) loses its
reason.

## D8 — Codex users install from a `release` branch, moved only at a release (2026-12-25)

The README's Codex install adds the marketplace with `--ref release`, and `scripts/release.sh` fast-forwards the
branch `release` to each version's tag (step 6b), never by hand and never forced. Asked on
[desk #838](https://github.com/fogbank-isles/desk/issues/838) and answered "A: 1". Why: Codex replaces an installed
plugin whenever its source changes, and each replacement cancels the `/hooks` approval that keeps the provenance log
running; following `main` (146 commits on 2026-12-15) left it off most of the time. A release branch keeps updates
coming at most once per release. **Rejected:** a fixed version in the README (option 2: no fix arrives until the
author reinstalls by hand), and following `main` with a warning (option 3, the default shipped in 0.48.40). Cost
accepted: a second public branch that every release must move (the script does it), and authors who added the
marketplace earlier reinstall once.
