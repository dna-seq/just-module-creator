# Two legs, one answer: PharmVar's function is CPIC's

**F281.** `check_pgx` tells an author it puts the row to two authorities that "disagree with each
other". PharmVar's own GeneFocus for CYP2C19 (PMID 32602114) says what it publishes:

> "PharmVar displays CPIC allele clinical function, using respective CPIC terms (increased, normal,
> decreased or no function or uncertain or unknown function. Alleles that have not been assigned
> function by CPIC are shown 'not available'."

A CYP2C19 module drafted from CPIC (`*1 *2 *3 *17`, clopidogrel), with `*17` then edited from
`increased_function` to `normal_function` so the CPIC leg leaves its tautology skip:

```
conflicts: [{allele: "*17", authored: normal_function, reported: increased_function, source: pharmvar},
            {allele: "*17", authored: normal_function, reported: increased_function, source: cpic}]
next_step: "2 allele function(s) differ from cpic, pharmvar."
```

**What it breaks on the old behaviour.** The two `reported` values are identical, because they are one
value. Over the whole of this host's two snapshots — built three months apart — 528 alleles are named
by both across nine genes and **none differs**. The PharmVar leg can therefore differ only by release
lag, never by a second panel's judgement, and the tautology skip that lets it stand in for an
independent check (upstream's design) rests on the same wrong reading.

The snapshots are operator-built and not redistributable (PharmVar terms §2), so only counts and the
tool's own output are recorded here.
