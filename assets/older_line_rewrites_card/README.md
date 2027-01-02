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

## 3. A yank leaves the withdrawn version's card behind (01:02 UTC, added after F346 was filed)

A second module, `test-sheep/test_card_after_yank`, published in order, from `yank_0_1_0/` and `yank_0_2_0/`:

| step | listed version | card title | card `license` | that version's own licence |
|---|---|---|---|---|
| publish 0.1.0, then 0.2.0 | 0.2.0 | Card probe, newer line | CC0-1.0 | CC0-1.0 |
| yank 0.2.0 | **0.1.0** | **Card probe, newer line** | **CC0-1.0** | **CC-BY-SA-4.0** |

No odd numbering is needed here: this is the documented answer to a bad publish. A version withdrawn because its
licence or description was wrong goes on lending both to the version people are sent back to, and in this run the
card is more permissive than the module. The first row also shows the way back: publishing a higher number rewrites
the card to match it.

**`registry_unyank` puts it right** (2026-12-31 21:06 UTC, plugin 0.48.72, registry still 0.45.2): 0.2.0 is listed again
and is `latest`, so the card, which had never moved, matches the listed version. A second unyank of the same version
answers the same success. 0.2.0 was yanked again afterwards and the record read back as before, so the evidence stands.

**Not measured:** `genome_build` (every spec is GRCh38), `icon`, `color`; production, where this
seat never publishes.

## 4. Registry 0.45.3: the card follows the listed version, its README does not (2027-01-01 00:53 UTC)

Plugin 0.48.72, polygon. Answers: `answers_registry_0_45_3.json`. The cards section 2 and 3 left wrong were already right
before the first call. The specs published were `spec_0_1_1/` with one sentence of the sentinel row changed (the
original rows are held by `test_card_after_yank@0.1.0`) and a README naming its version.

| step | `latest_version` | title, description, licence on the card | README on the card |
|---|---|---|---|
| publish 0.1.1 beside 0.2.0 | 0.2.0 | 0.2.0's | unchanged |
| delete 0.1.1 | 0.2.0 | 0.2.0's | unchanged |
| publish 0.3.0 | 0.3.0 | 0.3.0's | 0.3.0's |
| delete 0.3.0 | 0.2.0 | 0.2.0's | **0.3.0's, a version that is gone** |
| `registry_amend_readme` on 0.2.0 | 0.2.0 | 0.2.0's | 0.2.0's |
| unyank 0.2.0 of `test_card_after_yank` | 0.2.0 | 0.2.0's | 0.2.0's |
| yank it again | 0.1.0 | 0.1.0's | **0.2.0's** |

`registry_search` gave the same title and licence as the card each time. **F346 is fixed.** The README half is the
registry's documented behaviour (their 0.45.3 changelog), with the amend as its way out. Not read: `genome_build`
and `owner` with differing values (every spec here has one build and one owner), production.

**Icon and colour, 2027-01-02 04:46 UTC** (same plugin and registry; `answers_display.json`), with `spec_0_1_1/` given
another icon and colour per version. They follow `latest_version` too:

| step | `latest_version` | icon, colour on the card |
|---|---|---|
| before | 0.2.0 | database, #6435c9 (0.2.0's) |
| publish 0.4.0 (heart, #db2828) | 0.4.0 | heart, #db2828 |
| publish 0.1.2 (leaf, #21ba45) | 0.4.0 | heart, #db2828 |
| delete 0.1.2 | 0.4.0 | heart, #db2828 |
| delete 0.4.0 | 0.2.0 | database, #6435c9 |

The README stayed 0.4.0's after that last delete, as above, and was amended back to 0.2.0's.

## Reproduce

Publish `spec_0_2_0` as 0.2.0, then `spec_0_1_1` as 0.1.1, both to `target="test"`, reading
`registry_search(target="test", namespace=..., query="Card probe")` after each. The rows are
`assets/mt3243_heteroplasmy`'s, with one sentence added to the sentinel row so the two versions differ. When it is
fixed, the second read still says CC-BY-4.0.

## Left on the polygon

`test-sheep/test_card_after_yank`, 0.1.0 live and 0.2.0 yanked, whose card 0.45.3 corrected, README excepted;
`test-sheep/test_card_older_line@0.2.0` (corrected by 0.45.3) and
`test-sheep/test_mt3243_heteroplasmy@0.1.0`, whose publish put its README on that module's card. All are prefixed on
both halves, so `purge-test-data` collects them.
