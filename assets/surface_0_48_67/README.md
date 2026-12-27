# The 0.48.67 surface, measured: F334's fix, production on 0.45, and six new answers

Run 2026-12-27 20:45–21:05Z by the tester seat on the **installed consumer copy** of 0.48.67
(`~/.claude/plugins/cache/just-dna/just-module-creator/0.48.67`), each call through its own stdio server,
against just-dna-format / enricher 0.15.0 and registry client 0.45.0. Every answer is in
`answers_0_48_67.json`. Each arm below names the control that would have undercut it.

## 1. F334 is fixed for the arm it was found on, and only that arm

The rejected-key run (`ALPHAGENOME_API_KEY=not-a-real-key-probe-0-48-67`, `use=non_commercial`,
`threshold=2.8016`, on a copy of `assets/avi_knot_straddle`) now ends:

> The Atlas declined 1 request(s) and looked at no row (`refused`): the Atlas declined: chr16:53767092 A>G:
> API key not valid. Please pass a valid API key. Nothing about the module was checked; if it names the key,
> repair `ALPHAGENOME_API_KEY` where the server's environment sets it, and run the check again.

All three of the lead's claims hold: it quotes upstream's reason, names the variable, and says no row was
checked. The `ref_mismatch` sentence that F334 reported is gone from this arm — the code now counts findings
by kind (`Counter`) and glosses each kind separately, with a catch-all for the rest.

**Scope of the verdict.** Only the `refused` gloss is measured. The `ref_mismatch` gloss needs a key the
Atlas *accepts*, which this seat does not hold (U1), and the catch-all needs a third kind. "Fixed" here
means fixed for `refused`.

**Controls, both held.** An empty key still records `skipped: "no_credential"` with no finding; `offline=true`
still records `skipped: "offline"`. The three reasons still discriminate, so the new sentence is an addition,
not a rename.

**The upstream half is untouched, as expected.** The attestation this run writes still reads
`subjects: 1, findings: 1, skipped: null, detail: "1 refused: rs2151621660"`.
That is the upstream half, filed as S285 and accepted as RM756: stop at the first rejected key and record
`no_credential`. Upstream's correction: `subjects: 1` is the snapshot leg's local comparison, so the run did
compare something; it is the Atlas leg that looked at nothing.

## 2. Production moved to registry 0.45 / format 0.15 shortly before this ran

At 21:08 CET (20:08Z, before the first call here at 20:45Z) the person moved production (the registry's correspondence seat announced it). Everything the
409-refusal probe measured on 2026-12-27 against the 0.44.1 / 0.14.2 instance is now **historical**:

| | 0.44.1 production, 19:00Z | 0.45.0 production, 20:50Z |
|---|---|---|
| `registry_health.contract_compatible` | `false`, with a note naming both formats | **`true`**, `server_format` and `client_format` both 0.15.0 |
| `registry_download` of a catalog module | HTTP 409, destination left **empty** | **downloaded and verified**, 23 files |
| `registry_caches.remote_table_terms` | `null` on all 23 lanes | 22 `{}`, `cpic` populated with the same four CC0 tables |

`just-dna-seq/coronary` moved 2.4.17 → 2.4.18 under us, which is the sweep the registry seat warned of.
The three-valued reading of `remote_table_terms` (`null` ≠ `{}` ≠ populated) is now measured on **two real
server generations of the same instance**, which is stronger than the polygon/production pair it was found on.

Publishing to production is outside this seat's credentials, so "guarded writes work there" stays **unmeasured**.

## 3. `enrich_module` reports `subjects`, and the denominator is real

Offline, on untouched copies:

| module | `subjects` | `resolved` | independently counted |
|---|---|---|---|
| `hfe_hemochromatosis` | 12 | 12 | 13 rows in `variants.csv`, **12** distinct keys |
| `hirisplex` | 24 | 24 | **24** distinct rsIDs in `model_terms.csv` |

Both match a count taken from the authored tables, not from the tool. `subjects` is not the row count, and a
module with no `variants.csv` at all still gets a denominator from its model table. The `null` arm
("nothing counted them") is not reachable from a 0.15 server and stays unmeasured.

## 4. A `module_spec.yaml` that does not load gets words, with the old behaviour as the control

On a copy whose spec has an unclosed quote:

- **0.48.66**: `Error calling tool 'module_signature': module_spec.yaml is not valid YAML: …` — a tool error.
- **0.48.67**: `broken has no content signature: its module_spec.yaml does not load (… line 2, column 9 …).
  Fix the spec (validate_module names each problem) and ask again.`

`compare_modules` with one broken side still compares the rows (7 licensing rows unchanged) and reports
`content: "unknown"` with `left_content_signature: null` — **a broken side never reads as "no difference"**.
0.48.67 adds one `unknown` entry 0.48.66 did not have, saying the rows are compared without `defaults:`
folded in, so a value moved into or out of `defaults:` reads as a change there. The entry saying the content
verdict is unknown rather than moved was already in 0.48.66.

## 5. `check_pgx` names `pharmvar=false` only where it works — and it does work

Two arms, both `use="commercial"`, on copies of `cyp2c19_star_alleles`:

- **No no-sale row** (the `cpic_definitions` row removed from the copy, leaving CC0 `cpic`): the refusal ends
  *"Pass `pharmvar=false` to run the CPIC leg alone: CPIC's curation is CC0."*
- **The asset as shipped** (`cpic_definitions`, CC-BY-SA-4.0, `commercial_use=false`): *"The licence table
  records no-sale terms for cpic_definitions, so no leg can run commercially on this module, `pharmvar=false`
  included."*

**The advice was then taken, which is the control.** `pharmvar=false` on the first arm runs and returns; on the
second it is refused with the same sentence. The first arm's answer is also honest about what it proved:
`compared: 0` with a warning that every authored `function_status` still hashes to what the drafter wrote, so
each is a copy of the value it would be compared against — a check that could not fail, said out loud.

## 6. The summary-statistics pass says why a study went unread — three members measured

Same real study (`GCST008598`), same module:

| limits | `unread_reasons` | `unread` sentence |
|---|---|---|
| `study_seconds=0.5` | `time_limit` | "study record: time limit reached" |
| `study_seconds=60`, three consecutive runs | **`not_published`** | "the study publishes no harmonised/ folder" |
| one run, 2026-12-27 20:57Z | `unreachable` | names the harmonised-folder URL and `[Errno 111] Connection refused` |

The warning names the reason and reads it correctly: *"their variants are unchecked, not absent"*.

**`not_published` is this study's real state**, stable over three runs, and confirmed independently: the
harmonised URL answers **404** when `curl` reaches it. The `unreachable` run was a transport failure, and
`unreachable` was the honest label for that attempt — upstream's own gloss is *"the source was asked and never
answered (a failed request, not a no)"*, which is exactly what happened.

**The host's egress to `ftp.ebi.ac.uk:443` is intermittent**, not absent: plain `curl` on the same URL failed
twice and answered 404 once in three tries, and the tool itself got through on three consecutive runs
afterwards. An earlier draft of this file said the host could not reach EBI at all; that was a single
transient failure generalised into a host fact, and it is wrong.

**The successful-read path stays unmeasured** (U19), for a different reason than the host: no study was
located that publishes harmonised statistics *and* overlaps this module's variants. The GWAS Catalog's
download API answers `410` here, so finding one is itself work. `rows`, `found`, `not_in_study` and
`bytes_read` past the study record have never been non-empty in any run.

## 7. A polygon rehearsal, and the new `publish_notes`

`test-sheep/test_cyp2c19_0_48_67@0.1.0`, dry run then publish:

- dry run `valid: true, verdict: true, blocking: []`, one warning (no closure recorded);
- publish `content_signature sha256:13aec230…` — **identical to the dry run's**;
- `publish_notes: []`, an **empty list, not null**. Null means "not known"; the 0.45 server reports an empty
  list for a clean publish. The populated arm is unmeasured.

The rehearsal is left on the polygon, `test_`-prefixed on both halves so `purge-test-data` collects it.

Beside it, the documented 500-subject cap was met honestly: `metaprs_cad` (510 subjects) refused with
`HTTP 422 {'subject_count': 510, 'limit': 500}`.

## 8. F333's guard still holds, and is still owed

`draft_from_cpic(gene="CYP2C9", use="non-commercial", drugs=["phenytoin"])` refuses, naming RM754 and the
HLA-B condition, and leaves the directory with **zero entries**. `just-dna-enricher` in our lock is still
0.15.0, so the guard is correctly still in; it comes out when 0.15.1 lands.
