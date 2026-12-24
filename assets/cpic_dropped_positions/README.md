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

---

## Recheck on 0.48.60 (2026-12-24 11:16-11:34Z): F323 and F324 fixed, one arm newly broken

Installed copy 0.48.60 (format/compiler/enricher 0.13.1), own stdio server, the CPIC snapshot read through
`JUST_DNA_CPIC_CACHE` with `JUST_DNA_PIPELINES_CACHE_DIR` on a scratch path, so nothing was written to the real
cache. Every answer is in `draft_from_cpic_0_48_60.json`.

### F323: the consequence is now said per reason the run reported

| gene | drops | reasons | the sentence |
|---|---|---|---|
| CYP2C19 | 5 (`*2`, `*4`, `*35`) | all `ambiguity` | *"wrong for the 5 given as an ambiguity code (CPIC's `R` is A or G)"* |
| TPMT | 1 (`*1`) | all `notation` | *"right for the 1 given as a notation only where CPIC's value there is the reference"* |
| NUDT15 | 5 (`*1`, `*3`, `*6`, `*9`) | all `notation` | the same clause, count 5 |
| **CYP2C9** | 2 (`*36`, `*85`) | **one of each** | both clauses, joined: *"wrong for the 1 given as an ambiguity code …, and right for the 1 given as a notation only where CPIC's value there is the reference"* |

Each clause's count matches that reason's share of `dropped_positions`, and the two sum to the total. The
ambiguity claim is no longer said of a gene that has no ambiguity drop, which is what F323 was, and the warning
still stands on NUDT15's `*3`/`*6`/`*9`, which the first draft of F323 would wrongly have deleted.

**CYP2C9 is the arm nobody had run.** It was found by tallying `variant_allele` shapes per gene over
`allele_definitions.parquet`: CYP2C9 (1 IUPAC code, 3 notations) and CYP2D6 (44 and 23) are the only mixed
candidates, and unfiltered CYP2D6 is 16,290 diplotypes. Its second drop carries no rsID, and the log line falls
back to the coordinate:

```
2026-12-24T11:21:49Z cpic-not-drafted CYP2C9 *36 rs28371686 cpic_allele=S reason=ambiguity
2026-12-24T11:21:49Z cpic-not-drafted CYP2C9 *85 10:94949163 cpic_allele=DELT reason=notation
```

### F324: an unwritable log keeps the list

NUDT15 into a directory whose `logs/` was `chmod 555` before the run: `dropped_positions` holds all 5,
all three tables are written (40 / 23 / 276 rows), and the line ends *"not logged: logs/authoring.log could not
be written ([Errno 13] Permission denied: …)"* instead of nulling the list. Fixed.

### What the fix narrowed, and what that costs (F325)

0.48.59 guarded the whole trace with `except (OSError, ValueError)`; 0.48.60 moved the log write into a `try` of
its own that catches `OSError` alone. `cpic_trace.log_dropped` dedups by reading the existing log with
`read_text(encoding="utf-8")`, so a `logs/authoring.log` that is not valid UTF-8 raises `UnicodeDecodeError`, a
`ValueError`, which nothing now catches. Same gene, same injected log, two fresh directories:

| | 0.48.59 | 0.48.60 |
|---|---|---|
| the call | answers | **raises** `Error calling tool 'draft_from_cpic': 'utf-8' codec can't decode byte 0xff in position 33: invalid start byte` |
| `dropped_positions` | `null`, with *"the draft stands, but the positions it left out could not be traced"* | no answer at all |
| on disk | three tables plus `draft_rows.csv` and `licensing.csv` | the same five files, written and unreported |

Filed as **F325**. The blast radius was measured rather than reasoned: on the same directory, with the same
bad log, `review_logs` answers (*"1 log(s), 46 bytes … 0 finding(s)"*) and `trace_module` answers (its row list,
`unreadable_lines: 0`), neither raising. Both go through `logscan`, which reads with `errors="replace"`;
`provenance.append_move` opens for append and never reads. So `draft_from_cpic` is the one tool that raises.
**Seen, not filed** beside it: a field named `unreadable_lines` reads 0 on a log holding a line that cannot be
decoded — with `errors="replace"` the line is garbled rather than unread, and whether that counts is upstream of
the name, not of the code.

### The allele filter now keeps the gene's reference allele, and did not before

The release note says the filter *"keeps the gene's CPIC reference allele (CYP2C19 `*38`), as the docs now say"*.
Measured on both installed copies, fresh directories, `alleles=["*2","*17"]`:

| | 0.48.59 (enricher 0.13.0) | 0.48.60 (enricher 0.13.1) |
|---|---|---|
| `haplotypes.csv` holds | `*1`, `*17`, `*2` — **4 rows** | `*17`, `*2`, `*38` — **46 rows** |
| the filter's own line | *"kept 3 allele(s) ['*1', '*17', '*2'] (`*1` is always kept, and so is CPIC's `Reference` where it publishes one)"* | *"kept 3 allele(s) *17, *2, *38 (including CPIC reference *38)"* |

So this is a behaviour change in the installed enricher, not only a documentation correction: on 0.48.59 the
sentence promised CPIC's reference and the draft did not contain it. CPIC publishes no CYP2C19 allele named
`Reference` — it names it `*38`, which states 43 sites where `*1` states 1 — so 0.13.0's clause was a no-op for
this gene and the filtered draft carried the wrong reference allele. **TPMT is the control**: its reference
allele *is* `*1` (45 sites against `*38`'s 1), and `alleles=["*3A"]` gives `*1`, `*3A`, 46 rows on both copies.
A filtered PGx module drafted before 0.48.60 on a gene whose reference is not `*1` wants a re-draft.

**`*1` is kept on request**, as the docstring says: `alleles=["*1","*2"]` on CYP2C19 gives `*1`, `*2`, `*38`
and 45 rows, the line reading *"kept 3 allele(s) *1, *2, *38 (including CPIC reference *38)"*. Measured
11:56-11:58Z.

**Seen, not filed**: the sentence's gloss is always *"(CPIC's `R` is A or G)"*, and the ambiguity codes it is
said of are not always `R` — CYP2C19 drops on `R`, `M` and `Y`, CYP2C9's one on `S`. It reads as an example of
what an ambiguity code is rather than a claim about the rows, and the rows themselves carry `cpic_allele`
verbatim.

Upstream's gene-wide ambiguity warning still counts 5 for CYP2C19 while ours counts the 3 of `*2` that the kept
set left out, as the lead's probe list predicted. **Seen, not filed**: the two counts sit adjacent in `warnings`
with no shared scope word, but 3 is the right number for this module's README, which is what the line asks the
author to write, so the artifact is not wrong — only the reading is tight.
