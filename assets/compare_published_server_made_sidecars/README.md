# `compare_to_published` says a sidecar was "removed or emptied since" when the directory it was published from never had it

A reference example from the tester seat, 2026-12-15 18:46-18:49Z, plugin 0.48.38 (just-dna 0.11.0), polygon, host
MCP, unattended. Found beside a probe of `registry_yank` on several versions
(`assets/yank_only_version_hfe`, "Several versions").

## Subject

`data/interim/r71_yank_b`: a copy of the authored files of `assets/mt3243_heteroplasmy` (`module_spec.yaml`,
`heteroplasmy.csv`, `studies.csv`, `provenance.json`, `logs/`) with one conclusion reworded and logged. It was never
enriched here, so it holds no `resolution.csv`, `licensing.csv` or `verification.json`. Published from that state as
`test-sheep/test_mt3243_heteroplasmy@0.2.0` (18:47:41Z). The registry enriched it while publishing: its manifest lists
all three under `derived`.

## Call

`compare_to_published(target="test", spec_dir=r71_yank_b, namespace="test-sheep", name="test_mt3243_heteroplasmy")`,
about a minute after the publish, with nothing edited or removed in between (the publish itself added
`published.json`).

| field | answer | what is true |
|---|---|---|
| `content` | `same` | right |
| `unknown[licensing.csv]`, `unknown[resolution.csv]` | *"published, and absent from this directory: **removed or emptied since**, so there is nothing to compare"* | neither was ever here; the registry made both |
| `checks` | nine records, all `right_only` | right |
| `next_step` | *"Every authored row matches what was published. **9 check record(s) differ** … read their counts in `checks`"* | no record differs: this side has none |

## What it found

**F261** (`docs/dogfooding.md`).

## Reproduce

Copy the five authored entries above, change one conclusion (the content signatures of 0.1.0, 0.1.1 and 0.2.0 are
taken on the polygon), publish to the polygon without enriching, compare. Or compare any of the three versions'
authored files with its published version: `r71_yank_a` is 0.1.0, `r71_yank_c` is 0.1.1.
