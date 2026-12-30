# The served logo is the placed one; a download into a used folder is not the version it names

Run 2026-12-30, 03:02-03:06 UTC, tester seat, unattended: plugin **0.48.71** through the host's MCP wire, registry
**0.45.2** on both instances. Trimmed answers: `answers_0_48_71.json`.

## 1. Does the card's `logo_url` serve the bytes that were placed? (holds)

`module-logo` ends: *"its `logo_url` should name the file and serve the bytes you placed."* No tool of ours fetches
them, so `fetch.sh` did, on `test-sheep/test_logo_served` (polygon).

| step | `logo_url` names | served |
|---|---|---|
| `place_logo`, publish 0.1.0 | `logo.png` | the placed file's sha256 |
| amend 0.1.0 with another PNG | `logo.png`, the same address | the new file on the next read; the old bytes are gone |
| amend 0.1.0 with a JPEG | `logo.jpg` | the JPEG; `logo.png` answers 404 |
| publish 0.2.0 without a logo | null | 0.1.0 still serves its own |
| amend 0.1.0 with a PNG again | null | 0.1.0 serves it; the card, on 0.2.0, does not change |

0.1.0's artifact digest did not move through the swaps that were read back. The control is a name the manifest does
not list: 404. The responses carry no `Cache-Control` or `ETag`, and a swap keeps its address, so how long a browser
shows the old picture is the browser's choice (not measured).

## 2. `registry_download` into a folder that already holds a download (F348)

Section 1's folder, downloaded into again after the JPEG swap, held **both** logos. The same with real data, reads
only, on production's `just-dna-seq/bodybuilding`, which withdrew `pgs.csv` (nine polygenic scores) after 2.0.3:

| call | answer |
|---|---|
| download 2.0.3 into `work`, then 2.0.10 into `work` | *"Downloaded and verified"*, twice |
| `verify_artifact(work)` | `verified: true`, 2.0.10; `pgs.csv` is not mentioned |
| `compile_module(work)` | success, with `pgs.parquet`, 9 rows; `content_signature` c222979a… |
| control: 2.0.10 into an empty folder, compiled | no `pgs.parquet`; ef12504a…, the published signature |

So the withdrawn scores are back in a module that reads as 2.0.10. The compile does say `verification.json is stale:
… the spec has been edited since`, which is a true signal with a false cause: nobody edited it.

**It also overwrites.** A line added by hand to `README.md` in a downloaded 2.0.10, then the same download again: the
line is gone, the folder is byte-identical to a fresh one, and the answer is the same. Measured on the README; the
client writes every authored CSV in the same loop (read, `RegistryClient.download`).

`module-revise` and `module-status` both teach `dest="./work"`, whatever the version; `module-diff` uses `./v1` and
`./v2`. Neither the tool's description nor a skill says the folder should be empty.

Of the first 20 modules each instance lists, production's `bodybuilding` and `longevitymap` have an earlier version
with a table the latest lacks; many more differ by log files, which a later compile would publish.

Left on the polygon: `test-sheep/test_logo_served` 0.1.0 and 0.2.0, which `purge-test-data` collects.
