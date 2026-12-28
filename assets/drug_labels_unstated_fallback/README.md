# `check_drug_labels` says `unstated` skips, and it runs — F336

What this breaks: the tool's own description, *"**`use` is required**: ClinPGx forbids sale, so
`unstated` skips and `commercial` is refused."* Called with `use="unstated"` it compared 11 claims,
wrote the `regulator_label_agreement` record and reported `not_checked: null`.

Measured 2026-12-28 by the tester on the installed 0.48.67 (enricher 0.15.0), own stdio server, local
`drug_labels` lane `clinpgx_drug_labels_2026-08-05`, on copies of the ClawBio CYP2C9 module. Answers in
`answers_0_48_67.json`.

| `use` | `licensing.csv` | answer | attested |
|---|---|---|---|
| `non_commercial` | clinpgx declared | `compared: 11`, `not_checked: null` | yes |
| **`unstated`** | clinpgx declared | **`compared: 11`, `not_checked: null`**, byte-equal record | yes |
| `unstated` | **removed** | `not_checked: "not_permitted"`, `subjects: 0` | yes, as a skip |
| `commercial` | clinpgx declared | refused, nothing fetched | no |

So the skip is real, and what decides it is `licensing.csv`, not `use`. The run says so itself —
*"clinpgx: use 'non_commercial' read from licensing.csv, recorded by an earlier run"* — and the record it
writes names no `use` at all, so nothing downstream is misreported. **The defect is the sentence, not the
behaviour.**

The fallback is deliberate and documented one screen away: `check_variant_impact` writes *"`unstated`, the
default, does not, unless `licensing.csv` declares one"*. `check_pgx` words a third case. Only
`check_drug_labels` promises a skip it does not perform.

## What the probe also showed, and is not a finding

`check_drug_labels` on five more modules of the same 2026-09-20 set: CYP2D6 (9 compared, 5 differences),
CYP2C19 (13, 10), DPYD (5, 2), TPMT (1, 1), VKORC1 (2, 0). Every difference is `regulators_disagree` —
regulators contradicting each other, FDA "Testing Required" against PMDA "Actionable PGx" for
DPYD + fluorouracil — and `next_step` says neither side is authoritative and nothing fails a compile. The
`position` arms came back `unplaced`, `absent` and `unchecked`, read as three states and not as agreement.
