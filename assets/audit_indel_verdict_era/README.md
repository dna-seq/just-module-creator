# An older module meets a newer audit signal — F331

What this breaks: `audit_module`'s `indels_not_left_aligned` tells a module that **predates the
`left_aligned` column** that *"the enricher read no reference for them"*. No reference was ever
sought: format RM270 added the verdict after that module was drafted.

The signal's own docstring claims only this much, and this much holds:

> A row with an empty verdict was not checked, which is reported as such, never as aligned.

Both states land in `not_computed`, never in `clear` — the three-valued discipline is kept. What is
wrong is the **cause** the message asserts.

## Measured

Plugin 0.48.62 (installed copy), own stdio server, offline, 2026-12-25 19:20-19:30Z. The module is
this repository's own `assets/reference_examples/hfe_hemochromatosis`, with two real indels
(`rs1199530060`, `rs765804978`). Answers in `answers_0_48_62.json`.

| the module's `resolution.csv` | bucket | what it says |
|---|---|---|
| column present, both `true` (as shipped) | `clear` | *"all 2 indel(s) were checked left-aligned by the enricher"* |
| column **absent** (the pre-RM270 era) | `not_computed` | *"…the enricher read no reference for them…"* |
| column present, verdict **blank** | `not_computed` | **byte-identical to the row above** |

The second message is true of the third case and false of the second.

## Why it is worth a line

The owner's standing preference for a module being brought forward: *"Don't say 'broken' to user —
say: needs this this and this decision to work in latest."* An older module should be told it is out
of date, not that its reference was unreachable — the one is a decision for the author, the other
sends them looking at a cache or a `sequence_uri` that was never the problem. This plugin's whole
`to_current_state` stance is about bringing such modules forward, and this is the place that misreads
the era.

**The distinction is available and unused.** When present, `left_aligned` is field 20 of
`resolution.csv`'s header, so "the column is not there" and "the cell is empty" are separable before
a single row is read.

**The remedy it gives is right either way** — `enrich_module` writes the verdict and, for the older
module, adds the column. So the cost is the diagnosis, not the action, which is why this is low.

## Reproducing it

```sh
R=$(mktemp -d)
cp -r assets/reference_examples/hfe_hemochromatosis "$R/pre_rm270"
# drop the column that did not exist before format RM270, keeping every real row:
python3 - "$R/pre_rm270/resolution.csv" <<'PY'
import csv, sys
p = sys.argv[1]; rows = list(csv.DictReader(open(p)))
fields = [f for f in rows[0] if f != "left_aligned"]
w = csv.DictWriter(open(p, "w", newline=""), fieldnames=fields); w.writeheader()
for r in rows: w.writerow({k: r[k] for k in fields})
PY
```

Then `audit_module(spec_dir="$R/pre_rm270")` and read `not_computed`.

## What it does not settle

Whether any published module in the catalog is in this state. The pre-RM270 modules in this
repository (`fto_bmi`, `longevity_2026`, `mthfr_folate`, `fto_bmi_atlas`) all lack the column, but
none carries an indel, so none reaches the signal — the fixture above is the real shape assembled
from real rows, not a module found in the wild.
