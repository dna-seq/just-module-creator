# A patch to an older line rewrites the module's card, and a deleted version number is free

Run 2026-12-30, 00:48-00:51 UTC, tester seat, unattended: plugin **0.48.71** (the installed copy, through the
host's MCP wire) against the **polygon** at registry **0.45.2**. Trimmed answers: `answers_0_48_71.json`.

## 1. The version number a delete promises back

`registry_delete_version` answers *"The version number and the content claim are both free again."*
`assets/duplicate_content_polygon_remedy` measured the content half. This is the number half, on
`test-sheep/test_mt3243_heteroplasmy`, whose 0.1.0 that probe deleted.

| call, same new rows each time | answer |
|---|---|
| publish as 0.1.1, a number in use (the control) | refused, `HTTP 409: version_exists` |
| publish as 0.1.0, the deleted number | published, with a new `content_signature` and digest |
| `registry_download` 0.1.0 | verified; `heteroplasmy.csv`, `studies.csv`, `module_spec.yaml` and `README.md` byte-identical to the spec sent |

**Holds.** `latest_version` stayed 0.2.4, as it should. The refusal is **F347**: it is the bare code, and nothing we
ship explains it.

## 2. What that publish did to the card (F346)

The card had `readme: ""`. After the 0.1.0 publish it carried 0.1.0's README, with `latest_version` still 0.2.4. So a
throwaway module, `test-sheep/test_card_older_line`, asked the question directly, with the two specs kept here:

| step | `latest_version` | card title | card `license` |
|---|---|---|---|
| publish 0.2.0 (`spec_0_2_0/`) | 0.2.0 | Card probe, current line | CC-BY-4.0 |
| publish 0.1.1 (`spec_0_1_1/`) | 0.2.0 | **Card probe, older line** | **CC-BY-SA-4.0** |
| delete 0.1.1 | 0.2.0 | **Card probe, older line** | **CC-BY-SA-4.0** |

0.2.0's own manifest says "Card probe, current line" and CC-BY-4.0 throughout. `registry_search` returns
`test_card_older_line@0.2.0` with the older line's title, description and licence on one row, so a reader is told a
licence that version does not carry. After the delete, the card describes a version that no longer exists.

**Cause, read in the registry at v0.45.2:** `Repository.upsert_module` writes `title`, `description`, `icon`, `color`,
`genome_build`, `license`, `owner` and the README from whichever manifest was published last, while `latest_version`
is recomputed as the highest non-yanked SemVer. Their reference says the card carries "the newest spec's" prose.

**Not measured:** `genome_build` (both specs are GRCh38), `icon`, `color`; a yank, which moves `latest_version` down by
the same recomputation; production, where this seat never publishes. Whether publishing a newer version repairs the
card follows from the code and was not run.

## Reproduce

Publish `spec_0_2_0` as 0.2.0, then `spec_0_1_1` as 0.1.1, both to `target="test"`, reading
`registry_search(target="test", namespace=..., query="Card probe")` after each. The rows are
`assets/mt3243_heteroplasmy`'s, with one sentence added to the sentinel row so the two versions differ. When it is
fixed, the second read still says CC-BY-4.0.

## Left on the polygon

`test-sheep/test_card_older_line@0.2.0` (its card still wrong, as the evidence) and
`test-sheep/test_mt3243_heteroplasmy@0.1.0`, whose publish put its README on that module's card. Both are prefixed on
both halves, so `purge-test-data` collects them.
