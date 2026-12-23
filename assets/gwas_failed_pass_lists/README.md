# A GWAS pass that failed says "none" in three lists and "nothing counted" in every integer beside them

Run 2026-12-23 21:00-21:25Z by the tester on the installed 0.48.54, own stdio server, live against the GWAS
Catalog. Subject both times: a copy of `assets/fto_bmi` carrying two rsIDs — rs1421085 (a heavily studied FTO
association) and rs2152382691 (the withdrawn probe rsID, in no catalog).

The two runs differ only in whether the Catalog answered.

| field | run 1, the Catalog answered HTTP 429 | run 2, the pass completed |
|---|---|---|
| `success` | `false` | `true` |
| `rows` | `null` | `224` |
| `requests_made` | `null` | `219` |
| `unparsed_effects`, `unusable`, `p_value_underflows` | `null` | `0`, `0`, `3` |
| `covered` | `[]` | `["rs1421085"]` |
| `missing` | `[]` | `["rs2152382691"]` |
| `unanswered` | `[]` | `[]` |
| `warnings` | one line naming the 429 on one study's ancestries URL | three, about p-value underflows, missing effect alleles and mixed units |

Run 2 is the control that makes run 1 readable: the lists do populate when the pass completes, so their emptiness
in run 1 is not "this module has nothing to report". Both rsIDs were in the module both times, and in run 1
neither appears anywhere in the report.

**Who wrote the sidecar is not established, and the first reading of this probe got it wrong.** A
`gwas_effects.csv` of 225 lines does sit in run 1's directory, and it is tempting to read that as the failed run
writing a table it then reported nothing about. Its rows are stamped `fetched_at 20:53:58Z`; run 1's server only
began reading the Catalog at 20:56:09Z, and the file's mtime (20:58:02Z) is after run 1's report had already been
written (20:57:19Z). The writer was an earlier driver of mine that `timeout` killed at 115 s, whose server went
on working. So: whether a failed pass leaves a sidecar behind is **unmeasured here**, and run 1's 429 was
probably self-inflicted, two of my own passes reading the Catalog at once.

The integers get this right on purpose. `tools/passes.py`'s failure arm carries a comment saying so — *"`0` would
be a real answer… A counter that nothing counted is not a counter that counted nothing"* — and omits them, so
they read `null`. The same arm omits `covered`, `missing` and `unanswered`, but those are `list[str]`, not
`list[str] | None`, so omitting them yields `[]`, which is an answer: no rsID went unanswered, on a run where
every rsID did. Filed as **F318**.

`unanswered`'s own populated branch (enricher 0.13 RM606: an rsID whose Catalog pages timed out) is **not
measured here**. Run 2 met no timeout, and run 1 met a 429, which is a different arm. Nothing in our surface sets
the Catalog's page-read timeout, so provoking one means hammering EBI; it stays unmeasured, as the Europe PMC
`errorBean` branch did before a rate limit arrived on its own.

---

## Recheck on 0.48.57 (2026-12-23 22:44-22:46Z): fixed, and two fields were left behind

Installed copy 0.48.57, own stdio server. Both arms the fix names were measured, and **neither needed EBI to be
hammered**: the failing arm was provoked by pointing `HTTPS_PROXY` at `127.0.0.1:9`, so the Catalog request is
refused on this machine and the Catalog is never reached.

| field | failed run (proxy refused) | offline no-op | completing run (`study_facts=false`) |
|---|---|---|---|
| `success` | `false` | `true`, `skipped_offline: true` | `true` |
| `rows` | `null` | `null` | `224` |
| `covered` / `missing` / `unanswered` | `null` / `null` / `null` | `null` / `null` / `null` | `["rs1421085"]` / `["rs2152382691"]` / `[]` |
| `requests_made` | `null` | `0` | `2` |
| `associations_without_effect_allele` | **`0`** | **`0`** | `38` |
| `effect_units` | **`[]`** | **`[]`** | `['%', 'L', 'mmol/L', 'unit', 'z score', 'z-score']` |

F318 itself holds fixed: the three lists are null in both states where nothing was asked.

The last two rows are **F321**. They are the same shape the fix was about — `0` of 223 associations lacking an
effect allele, and no units seen — stated about associations that were never fetched. The completing run is the
control that makes them readable: there the two fields carry 38 and six units, so `0` and `[]` are not what this
module looks like.
