# A dry run that named three title-quoted papers, and a result that did not

`check_report.json` is the polygon's raw `CheckReport`, kept 2026-12-15 20:27Z (registry 0.38.3, format 0.11.0) from
`registry_check(target="test", literature=true, acmg=true)` on `data/interim/r68_f44_baseline`: 69 study rows over three
papers, every `provenance_quote` its paper's title. Nothing was published. 192 s.

The registry answered: `literature.titles_as_quotes` holds all three PMIDs, `quotes_authored: 69`, `quotes_found: 0`,
`quotes_unchecked: 69`; `acmg` checked 207 rows against list 3.3. Plugin 0.48.39 returned `verdict: true` with
`blocking`, `non_blocking` and `unchecked` empty: it never read either block (**F44**, RM152).

`quotes_found: 0` beside the titles is worth a look: upstream's field says such quotes "are counted in `quotes_found`",
which holds only where an article's text was retrieved.

`tests/test_dryrun.py` reads this file.
