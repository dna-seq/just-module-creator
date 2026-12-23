# Integration ledger: just-dna-registry 0.41

Read at: `v0.42.0`

# Ledger: upstream INTEGRATION_0_41.md (just-dna-registry, tag v0.42.0) against just-module-creator

Source: `git -C /sources/just-dna-registry show v0.42.0:docs/INTEGRATION_0_41.md` (96 lines). Read at the tag our lock
installs; the note is byte-identical at `v0.41.0`, its own minor's tag (checked with `diff`). Checked with
`scripts/integration_ledger.py 0.41 --upstream registry`. The one id the note names is the registry's `S44` (our F278).

Lock (checked by `importlib.metadata` in this worktree's `.venv`): `just-dna-registry` 0.42.0, format 0.13.0. The
installed `RegistryClient.__init__` takes `store=` and `just_dna_registry.catalog_index.CatalogIndex` exists (checked by
import). Built on branch `adopt-0.13` under RM180 (the 0.41 lock first came in as RM179, `40ca7f7`).

**What this minor is to us.** 0.41 makes a public HuggingFace store a read-only fallback catalog. The note itself says no
public store exists yet and not to rely on the fallback until it names the repo; production still serves its own files.
So every store row below is **not ours yet**, for that reason, and is to be revisited when a later note names the repo:
our one client constructor, `src/just_module_creator/targets.py:92`, passes no `store=`. Nothing the store changes
reaches a client that never names it (the note's §1).

States: **carried** (code, test or skill named), **not ours** (why, or whose), **owed** (an RM in `docs/ROADMAP.md`).
None of this minor's rows is owed.

| item (doc heading or id, quoted short) | concerns us? | evidence in our tree (path:line, or NONE FOUND) | note |
|---|---|---|---|
| Title: "Integrating registry 0.41 — what changes against 0.40" | yes | per row below | carried, with the store rows not ours yet |
| "No public store exists yet" (tested against a stand-in; build on the names, do not rely on the fallback) | no | `src/just_module_creator/targets.py:92` (no `store=`) | not ours yet: the note names no repo |
| "What 0.41 is": a public store, read-only, format contract stays 0.12 | no | `pyproject.toml:84` | not ours: the format half is superseded by registry 0.42's format 0.13 floor (ledger `REGISTRY_0_42.md`); the store half is the rows below |
| "1. What you must change" | yes | per bullet below | carried |
| §1 a client that never names the store works as it did; the server answers a pre-0.41 client's file fetch itself (`X-Registry-Client-Version`) | yes | `pyproject.toml:146` (`just-dna-registry>=0.42.0,<0.43`) | carried: our client is 0.42 and sends its version itself |
| §1 "If you fetch `.../files/{file}` with an HTTP client of your own, make it follow redirects" | yes | `.venv/lib/python3.14/site-packages/just_dna_registry/client.py:532` (the installed client follows redirects on `/files/`); `src/just_module_creator/net.py:215` (our own `HttpService` follows redirects) | carried: no tool of ours fetches `/files/` itself; `registry_download` (`src/just_module_creator/tools/advanced.py:241`) goes through the client |
| "2. The store's index, `index.json`" | no | NONE FOUND (nothing of ours reads an index) | not ours yet: read only by a client given a store |
| §2 `index_schema` is `1`; refuse a number you do not know | no | NONE FOUND | not ours yet: the installed client reads it |
| §2 `server.format` held to `version.contract_compatible` | no | NONE FOUND | not ours yet: the installed client's `assert_compatible` |
| §2 `modules[]` cards without counters; `latest_version` newest not yanked or `null` | no | NONE FOUND | not ours yet |
| §2 `commit` pins a version's files at `resolve/{commit}/` | no | NONE FOUND | not ours yet |
| §2 `listed: false`: leave it out of your listing | no | NONE FOUND | not ours yet: `registry_search` asks the registry, which already hides it |
| §2 `namespace_aliases`: follow before looking a module up | no | NONE FOUND | not ours yet |
| §2 the index can be behind the registry; a hand deletion answers `404` until it follows | no | NONE FOUND | not ours yet |
| §2 a version's files at `data/{namespace}/{name}/{version}/` | no | NONE FOUND | not ours yet |
| "3. Reading it with `RegistryClient`" | no | `src/just_module_creator/targets.py:92` | not ours yet: our constructor takes no store |
| §3 `RegistryClient("hf://datasets/ORG/REPO")` and `store="ORG/REPO"`; CLI `--url` / `$REGISTRY_STORE` | no | NONE FOUND (no `REGISTRY_STORE` read in `src/`) | not ours yet; when adopted it is a setting in `.env.template` and `targets.client` |
| §3 the reads that answer from the store (`list_modules`, `get_module`, `resolve_version`, `versions`, `manifest`, `logs`, `download`, `get_tarball`, `server_version`, `assert_compatible`) | no | NONE FOUND | not ours yet |
| §3 everything else raises `StoreCannotAnswer`, a `RegistryError` | no | NONE FOUND (no `StoreCannotAnswer` in `src/`) | not ours yet: every registry tool already catches `RegistryError`, so a refusal would reach the caller as words |
| §3 a filter the index cannot apply raises, never ignored | no | NONE FOUND | not ours yet: `registry_search`'s `gene`, `sort` and `group` would meet it |
| §3 a counter is `None` (`downloads`, `stars`, `views`, `review_count`, `avg_rating`): unknown, not zero | no | NONE FOUND | not ours yet; to check on adoption: every tool that prints a counter must read `None` as unknown |
| §3 a format mismatch is the same `VersionMismatchError` | no | NONE FOUND | not ours yet |
| §3 integrity: `IntegrityError` on a hash mismatch | no | NONE FOUND | not ours yet: the installed client raises it, and `registry_download` already returns a `RegistryError` as a failure |
| §3 one reader sees one commit for up to five minutes | no | NONE FOUND | not ours yet |
| §3 "Use one client for a batch" | no | NONE FOUND | not ours yet; on adoption, `targets.client` builds a client per call, which this would cost |
| §3 three small differences from the API (`owner=`, readme after a yank, hidden namespace `404`) | no | NONE FOUND | not ours yet |
| §3 with `store=`: registry first, store on connection failure or 502/503/504, one warning, `answered_by_store`; nothing written while the store answers | no | NONE FOUND | not ours yet; on adoption `answered_by_store` is attribution, which `RouteInfo.answered_by` owes the caller (CLAUDE.md §2) |
| "4. Operators" | no | n/a | not ours: operator/server |
| §4 `registry fill-store`, `REGISTRY_HF_REPO_ID` has no default, `/health` gains `index` on such a server | no | NONE FOUND (`registry_health` does not read `index`) | not ours: operator/server; `index` appears only on a store-backed server |
| "5. What changed since the preview" | yes | per bullet below | carried |
| §5 `start` alone is a key on a lane table with no `chrom` column (S44): MITOMAP's `mitomap-mmutation`, `mitomap-rtmutation` | yes | `src/just_module_creator/tools/proxy.py:502-504` (`registry_lane_lookup` passes `lane_tables` and `lane_rows` keys through verbatim, hides no column); `docs/previous_issues.md:427` and `docs/just-dna-format-pending-fixes.md:116` (our F278, filed as the registry's S44) | carried: we never hid `start`, so there is nothing to stop hiding; the registry's S44 here is its own series, not format's S44 |
