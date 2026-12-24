# Integration ledger: just-dna-registry 0.43

Read at: `v0.43.0`

# Ledger: upstream INTEGRATION_0_43.md (just-dna-registry, tag v0.43.0) against just-module-creator

Source: `git -C /sources/just-dna-registry show v0.43.0:docs/INTEGRATION_0_43.md`, the minor's own and only tag,
which our lock installs. Checked with `scripts/integration_ledger.py 0.43 --upstream registry`. Ids named: the
registry's `S46` (our F316's registry half).

Lock (checked by `importlib.metadata` in the `adopt-registry-0.43` worktree's `.venv`): `just-dna-registry` 0.43.0;
`just-dna-format`, `-compiler` and `-enricher` stay 0.13.0. Floor raised to `>=0.43.0` (`pyproject.toml`, no ceiling,
D6): a 0.42 client parses a caches report through a `ProxyLiveLeg` with no `closed_because` field and drops it
(measured 2026-12-24 with `uv run --isolated --no-project --with 'just-dna-registry==0.42.0'`).

**Not yet seen live.** Both fields come from the server; until the instances serve 0.43 (deploy expected 2026-12-24
03:00 CET) a module detail carries no `drafted_from` and a leg no `closed_because`, and the tests below are guards
built from upstream's installed models and producers, not red-on-HEAD tests of a behaviour we changed.

States: **carried** (code, test or skill named), **not ours** (why, or whose), **owed** (an RM in `docs/ROADMAP.md`).
None of this minor's rows is owed.

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree | note |
|---|---|---|---|
| Title: "Integrating registry 0.43 — what changes against 0.42" | yes | `docs/CHANGELOG.md` (the registry 0.43 entry) | carried: per row below |
| "1. What you must change": nothing, format stays 0.13 | yes | `pyproject.toml` (`just-dna-registry>=0.43.0`, format pins unchanged); `tests/test_dependency_pins.py` | carried: a floor raise only, no lockstep with a deploy |
| "2. New in answers you already read" | yes | per bullet below | carried |
| §2 `GET /modules/{ns}/{name}`: `drafted_from`, a list of `{source, dataset}` or `null` | yes | `registry_get_module` (`src/just_module_creator/tools/research.py`) passes the payload through whole; its description names the field; `tests/test_routing.py::test_registry_get_module_carries_drafted_from_in_all_three_states` | carried |
| §2 it is the publisher's word; an entry may name a paper or a person | yes | `registry_get_module`'s description ("the publisher's word, and an entry may name a paper or a person") | carried |
| §2 it says nothing of a newer release; do not compare labels | yes | `registry_get_module`'s description ("do not compare labels to infer one") | carried: nothing of ours computes one |
| §2 `dataset: null`, `[]`, `null`: render the three differently | yes | `registry_get_module`'s description names each; the test sends all three and reads each back as sent | carried: we render nothing ourselves, so the guard is that none is coalesced |
| §2 a detail read from a store (`hf://...`) answers `null` | no | n/a | not ours: we read details over HTTP only (`client_for`); the null case is the third state above |
| §2 `GET /caches`: `proxy_live_legs[].closed_because` | yes | `CacheReport.proxy_live_legs`' description (`src/just_module_creator/models.py`); `registry_caches`' `note` names each closed leg with the sentence (`src/just_module_creator/tools/proxy.py`); `tests/test_routing.py::test_registry_caches_names_each_closed_live_leg_with_the_instances_reason` | carried: legs built by upstream's own `live_legs` |
| S46: `open` false also where the switch is on and the client is missing; the pass is `skipped` with the same sentence | yes | `remote_derive`'s F317 branch reads any status but `planned` as a plan not made, in the instance's words (`src/just_module_creator/tools/proxy.py`); `tests/test_routing.py::test_a_plan_the_instance_skipped_says_its_own_outcome` (sentence from upstream's `leg_closed_because`) | carried; F316's registry half in `docs/just-dna-format-pending-fixes.md` |
| "3. For authors" | yes | per bullet below | carried |
| §3 `drafted_from` is only as good as `licensing.csv`; fill `dataset` on a hand-added `annotation` row | yes | `skills/module-tables/references/licensing.md` (the `dataset` bullet under "The columns that carry judgement") | carried |
| §3 `/check?variant_impact=` no longer suggests the Atlas near `impact_threshold`; the warning names a rounded interval | yes | `registry_check`'s description (`src/just_module_creator/tools/registry.py`): a row too close to the threshold is named and left undecided, and a threshold slightly off decides it, upstream's remedy; `VariantImpactReport.refined`'s description (`src/just_module_creator/models.py`) | carried: the description had said the registry asked the Atlas for those rows, which no release did. Our own `check_variant_impact` does ask, and the enricher drops the score it gets back (compiler RM658, open), so `refined` no longer says "resolved"; the warning itself passes through verbatim |
| "4. What changed since the preview" | yes | per bullet below | carried |
| §4 preview sent at `b2142cf`; `closed_because` since (S46) | yes | the §2 and S46 rows above; the liaison's preview branch `liaison/preview-registry-0.43` | carried |
| §4 the servers named `registry.just-dna.life` and `polygon.just-dna.life`; the longer names stay | no | `src/just_module_creator/settings.py` (`DEFAULT_REGISTRY_URL`, `DEFAULT_POLYGON_URL` keep the longer names) | not ours to move: both names serve the same boxes, and a default URL change is a separate decision with nothing gained now |
| §4 upstream packages pinned `~=0.13.0` | yes | `pyproject.toml` (format, compiler, enricher pinned to the 0.13 minor) | carried: the same range ours holds (D6), so nothing resolves differently |
| §4 operators: a HuggingFace-store server no longer reads an old folder listing | no | n/a | not ours: operator |
