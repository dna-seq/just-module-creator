# What `draft_from_cpic` says about the positions it did not draft (RM184, issue #19)

Run 2026-12-24 03:16-03:33Z by the tester on the **installed 0.48.59**, own stdio server, against the CPIC
snapshot lane this machine holds. Every answer is in `draft_from_cpic_0_48_59.json`, the worktree path replaced
by `<WORKTREE>`.

The release's claim: `draft_from_cpic` returns `dropped_positions`, each position of a kept allele that no
`haplotypes.csv` row carries, with the value CPIC gave and upstream's reason, and a real run appends each to
`logs/authoring.log` **once**.

## The claim holds, on five controls that could each have failed

| state | `dropped_positions` | the log |
|---|---|---|
| CYP2C19, `dry_run=true` | 5 entries | no `logs/` directory is created, and the line says *"a real run logs each"* |
| CYP2C19, first real run | the same 5 | 5 lines; *"5 newly logged to logs/authoring.log, 0 already there"* |
| CYP2C19, run again into the same directory | the same 5 | still 5 lines; *"0 newly logged, 5 already there"* |
| CYP2C19, `alleles=["*17"]`, **fresh** directory | `[]` | nothing logged, no `logs/` directory |
| CACNA1S | `[]` | nothing logged, no `logs/` directory |
| CYP2C19, `offline=true`, no snapshot | **`null`** (the draft is `skipped`) | nothing |
| CYP2C19, `logs/` at `chmod 555` | **`null`**, the draft stands | the failure is named (below) |

`[]` and `null` are kept apart, which is the half worth pinning: a gene with nothing dropped answers *nothing was
dropped*, and a draft that never ran answers *nobody counted*. Running the same draft twice does not double the
log, and the dedup is on the line's whole body after the timestamp, so a value with spaces does not break it.

**The allele filter control is the one that needs a fresh directory.** `dropped_positions` is scoped to the
alleles *the module holds*, not to the alleles one run kept — the field says so. Re-run with `alleles=["*17"]`
into a directory that already holds the full CYP2C19 draft and the `*2`, `*4` and `*35` positions are still
listed, correctly: those positions have no row there. Into a fresh directory the same call answers `[]`, and
`*17` gets a real `rs12248560` row — the same rsID that `*4` had dropped as `Y`. So the drop is per (allele,
position), and the filter is honoured.

## What the release note names, and what the snapshot actually gives

The changelog names *"CYP2C19 `*2`'s three `R` positions"*. The measured answer is **five** positions across
three haplotypes and three codes:

```
*2  rs12769205 R   *2  rs58973490 R   *2  rs3758581 R   *35 rs17882687 M   *4  rs12248560 Y
```

and the mechanism is wider than ambiguity codes. TPMT drops one position on `*1` with `cpic_allele: DEL` and
`reason: notation`; NUDT15 drops five across `*1`, `*3`, `*6` and `*9`, with values like `GAGTCG(3)` and
`GAGTCG(3) OR GAGTCG(4)`, every one `notation`. The structured field carries `reason` correctly in all of them.

## What the prose says that the answer does not: F323 and F324

Two findings came out of these runs, both low and both ours:

- **F323** — the warning's explanation is pinned to the ambiguity case. On TPMT and NUDT15, where every drop is
  `reason: notation`, the sentence still reads *"which is wrong for an ambiguity code (CPIC's `R` is A or G)"*.
  Its other clause fails on a narrower set: only on a `*1` drop (TPMT's one, two of NUDT15's five) is *"a
  matcher can read the position as the reference base"* not the wrong reading. CYP2C19 is the control where the
  whole sentence fits.
- **F324** — with `logs/` unwritable the positions were computed and then thrown away: `dropped_positions` is
  `null` with *"the positions it left out could not be traced"*, though the trace succeeded and only the append
  failed. The field's own `Null:` list names a refused or skipped draft and upstream's own client, not a log the
  author cannot write.

## The log lines

```
2026-12-24T03:17:24Z cpic-not-drafted NUDT15 *3 rs746071566 cpic_allele=GAGTCG(3) OR GAGTCG(4) reason=notation
```

ISO-8601 UTC, no absolute path, one line per (gene, haplotype, rsID). The value is not quoted, so a reader
splitting on whitespace would take `OR` and `GAGTCG(4)` for fields of their own. Seen, not filed: nothing in this
plugin parses the line, the dedup compares whole bodies, and `logs/authoring.log` is a record for a person.

## What this run did not measure

A gene whose drops mix `ambiguity` and `notation` in one answer (CYP2C19 is all ambiguity, TPMT and NUDT15 all
notation), and `dropped_positions: null` from upstream picking its own CPIC client — the other arm the field's
description names.
