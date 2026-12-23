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
| `gwas_effects.csv` written | **yes — 224 associations and the `not_found` row** | the same 225 lines |

Run 2 is the control that makes run 1 readable: the lists do populate when the pass completes, so their emptiness
in run 1 is not "this module has nothing to report". Both rsIDs were in the module both times, and in run 1
neither appears anywhere in the report.

**The failed run was not a run that asked nothing.** It read the association pages, wrote `gwas_effects.csv`, and
met the 429 afterwards, on a study's ancestries page. The two files differ only in their `fetched_at` column
(`20:53:58Z` against run 2's), so the table run 1 reported nothing about is the same table run 2 reported 224
rows for. The sidecar is merge-not-clobber — the tool's own note says so — so a re-run after that report keeps
what run 1 wrote.

The integers get this right on purpose. `tools/passes.py`'s failure arm carries a comment saying so — *"`0` would
be a real answer… A counter that nothing counted is not a counter that counted nothing"* — and omits them, so
they read `null`. The same arm omits `covered`, `missing` and `unanswered`, but those are `list[str]`, not
`list[str] | None`, so omitting them yields `[]`, which is an answer: no rsID went unanswered, on a run where
every rsID did, on a run that had just written a row for one of them. Filed as **F318**.

`unanswered`'s own populated branch (enricher 0.13 RM606: an rsID whose Catalog pages timed out) is **not
measured here**. Run 2 met no timeout, and run 1 met a 429, which is a different arm. Nothing in our surface sets
the Catalog's page-read timeout, so provoking one means hammering EBI; it stays unmeasured, as the Europe PMC
`errorBean` branch did before a rate limit arrived on its own.
