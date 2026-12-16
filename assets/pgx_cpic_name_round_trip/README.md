# Drafted from CPIC, unmatchable against CPIC

**F280.** `draft_from_cpic` strips whitespace from an allele name; `check_pgx` keys on CPIC's own
spelling. For DPYD the two disagree, so a drafted row cannot be checked against the release it was
copied from.

| CPIC publishes | the drafter writes |
|---|---|
| `c.1905+1G>A (*2A)` | `c.1905+1G>A(*2A)` |
| `c.1679T>G (*13)` | `c.1679T>G(*13)` |
| `c.2846A>T` | `c.2846A>T` (matches) |
| `Reference` | `Reference` (matches) |

Drafted with `--alleles` of three plus `Reference`, then one cell edited so the CPIC leg runs:

```
compared: 2   conflicts: []
next_step: "2 authored function(s) compared against cpic, pharmvar and none differs."
verification.json detail: "... 2 authored claim(s) name an allele no consulted authority states a
                           function for, so they were not checked"
```

**What it breaks on the old behaviour.** Half the rows are outside the comparison and the tool's own
answer says only that none differs; the shortfall upstream wrote into `detail` is dropped on the way
out. Before any edit the same module answers honestly (`compared 0`, "Nothing was compared"), so the
misleading sentence arrives exactly when curation has started.

The edited cell is itself one of the unmatched rows: `c.1905+1G>A(*2A)` was set to `normal_function`
against CPIC's `no_function`, and the run reported none differs. Fourteen of DPYD's 84 CPIC alleles
carry a space in their name and all fourteen are graded; the other seventy match, which is what makes
the shortfall easy to read past.
