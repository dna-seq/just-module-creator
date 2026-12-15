# toolbox's description names nine of its thirteen groups and a size neither listing has (F242)

Probe of 2026-12-15 02:55-02:57Z, tester, plugin 0.48.36, host MCP (the roster) and this checkout in process (the
sizes), unattended. Written 2026-12-15T02:57Z.

## The claims

`toolbox`'s description, which every session lists because `toolbox` is in `CORE`:

- *"The groups are `evidence` …, `identifiers` …, `pgx` …, `passes` …, `review` …, `integrity` …, `catalog` …,
  `publish` …, `closing` …"*: nine names.
- *"`JMC_TOOLBOX=layered` holds the non-core groups here and is measured at 40,800 tokens of context."*

## What the tool answers

`toolbox()` (host MCP, 0.48.36): *"80 tools in 13 groups, about 81914 tokens if you listed them all"*. The four
groups the description does not name are `catalogue_checks` (check_acmg, check_repeat_bands,
check_literature_coverage), `drafting` (draft_from_civic, _mitomap, _pubmind, _strchive), `people` (registry_members,
_profile, _star, _review, _reviews) and `snapshots` (registry_caches, registry_lane_lookup, provision_caches,
remote_derive, remote_draft): 17 of the 80 hidden tools.

`layered_size.py` here lists a server built with `JMC_TOOLBOX` set, summing `model_dump_json(exclude_none=True)`
lengths ÷ 4, the estimate `tests/test_toolbox.py::test_layering_saves_what_it_claims` uses:

```
nice -n 18 uv run python assets/toolbox_docstring_roster/layered_size.py layered   # 21 tools, 26966 approx tokens
nice -n 18 uv run python assets/toolbox_docstring_roster/layered_size.py flat      # 101 tools, 118780 approx tokens
```

(Corrected 2026-12-15 ~03:05Z: the first version of the script used `json.dumps`, which escapes non-ASCII and adds
separator spaces, and gave 28,218 and 124,136.) Neither reading of 40,800 matches: the layered listing is about 27,000, the held groups about 81,900. No test pins the
number; the test pins only that layer one is under half of everything.

## What it costs

A session in layered mode that reads the description to learn what it can reveal is told nine group names; asked for
`drafting` or `snapshots` by name it would find them only by calling `toolbox()` first, which the description does
say to do when a skill names an unseen tool. The size is a counted claim in prose that has drifted as groups were
added (c2df9b0 drafting, c8c1076 catalogue_checks, a9fae2b people, 51b0ada snapshots).
