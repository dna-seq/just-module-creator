# `registry_stats` names the namespace and drops the group, when the server filtered by both

F273, found 2026-12-16 01:17-01:20Z (`date -u` at 01:20Z) by the tester, plugin 0.48.39, polygon, host MCP, unattended.

## What was run

Read-only calls to `registry_stats(target="test", ...)` on the polygon (`https://module-polygon.just-dna.life`),
one at a time, in this order:

| Call | `message` says | `modules` | `stars` |
|---|---|---|---|
| `namespace="test-sheep"` | Totals over namespace test-sheep | 23 | 0 |
| (after `registry_star` on `test-sheep/test_hfe_hemochromatosis`) `namespace="test-sheep"` | Totals over namespace test-sheep | 23 | 1 |
| no filter | Totals over the default listing | 54 | 0 |
| `group="all"` | Totals over listing group all | 54 | 0 |
| `group="test"` (first try) | HTTP 500 Internal Server Error | — | — |
| `group="test"` (second try) | Totals over listing group test | 45 | 0 |
| `group="curated"` | Totals over listing group curated | 0 | 0 |
| **`namespace="test-sheep", group="curated"`** | **Totals over namespace test-sheep** | **0** | 0 |
| `namespace="test-nobody-probe"` (no such namespace) | Totals over namespace test-nobody-probe | 0 | 0 |
| `group="no-such-group-probe"` | HTTP 422, the pattern `^(all|featured|curated|popular|new|test)$` | — | — |

## What broke

The description: *"Totals over the modules a listing shows ... for one `namespace` or listing `group`."* Both
arguments are accepted together and sent together, and the server applies both: `test-sheep` has 23 modules, and
`test-sheep` inside `curated` has 0. The message names only the namespace, so the reader is told *"Totals over
namespace test-sheep ... modules: 0"*. `data.group` does echo `curated`; the sentence a model repeats does not.

The cause is `research.registry_stats`' `scope`: `namespace` wins the conditional and `group` is never named. Either
the scope names both, or the tool refuses the pair, as the description's "or" suggests.

## What held

- `registry_star`: star gives `stars: 1, starred_by_me: true`; a second star stays at 1; unstar gives 0, a second
  unstar stays at 0; a missing module gives `HTTP 404: module_not_found`. The namespace total followed the star
  (0 → 1). The card was left at 0 stars, as found.
- `registry_reviews`: an empty list with "0 highlighted by its owner"; `version="9.9.9"` gives `version_not_found`,
  a missing module `module_not_found`.
- A bad `group` value is passed through as the server's 422, which names the vocabulary.

Seen, not filed: the single `group="test"` 500 cleared on retry (passed through as the server's own refusal); a
namespace that does not exist reads as an empty one, all zeros, which is literally what its listing shows. A
`registry_star(target="prod")` was stopped by the host's auto-mode classifier before it ran; this seat holds no
production account anyway.
