# An allele no panel grades, put to `check_pgx`

**F282.** PharmVar states no function for any allele of CYP3A4 or CYP4F2 — its snapshot reads
`function not assigned` throughout, which its own GeneFocus papers gloss as "not assigned by CPIC".
A module naming one such allele with a hand-authored `function_status` should be told nothing was
compared. It is told the panel disagrees.

Two one-row modules, each `allele_function.csv` alone, authored by hand from the literature:

| module | row |
|---|---|
| `cyp3a4_star22.csv` | `CYP3A4,*22,,decreased_function` |
| `cyp4f2_star3.csv` | `CYP4F2,*3,,decreased_function` |

`check_pgx(spec_dir, use="non_commercial")` on 0.48.39, both snapshots local:

```
conflicts: [{gene: CYP3A4, allele: "*22", authored: decreased_function,
             reported: function_not_assigned, source: pharmvar}]
compared: 1          verification.json: subjects 1, findings 1
```

**What it breaks on the old behaviour.** `reported` is PharmVar's words for an absence, arriving as a
value: `_read_pharmvar` maps only an *empty* string to `None`. `function_not_assigned` is not in
`VALID_FUNCTION_STATUS`, so no authored cell can equal it and every ungraded allele is a certain
conflict, counted in the denominator as a comparison that was put. CPIC's absence on the same allele
is `None` and is silent, which is the behaviour the docstring promises for both. Six of PharmVar's
fifteen genes state no function for any allele: CYP1A2, CYP2A6, CYP2A13, CYP2C8, CYP3A4, CYP4F2.

Both statuses were read from the literature, not from either panel: CYP3A4\*22 (rs35599367) from
PMID 21903774 and PMID 26488616, CYP4F2\*3 (V433M) from PMID 19297519.
