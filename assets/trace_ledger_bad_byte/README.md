# `trace_module` and a ledger byte it cannot decode — F328

What this breaks on the old behaviour: **one byte in `logs/trace/*.jsonl` that is not valid UTF-8
takes the whole answer away**, in a tool whose answer already has a state for a line it cannot use.

`TraceReport.unreadable_lines` is described as *"Ledger lines that did not parse; never skipped
silently."* It counts a line that is not JSON. A line that is not decodable is not counted, not
skipped and not reported: `trace_module` raises, and the join over every authored row is lost.

`trace.read_ledger` reads each ledger with `path.read_text("utf-8")` — strict. The same repository's
`logscan` reads a log with `errors="replace"` and says why in a comment, so the two readers of the
same module's `logs/` disagree about what a bad byte means.

## The three states, measured

Plugin 0.48.60 (installed copy), own stdio server, offline, 2026-12-24 23:10-23:13Z. Answers in
`answers_0_48_60.json`.

| the ledger | `unreadable_lines` | the call |
|---|---|---|
| clean | 0 | answers: 1 ledger, 9 events, 4 rows, 2 decisions |
| a line that is not JSON | **1** | answers, the rest intact |
| a line whose write was interrupted mid-character | — | **raises**, no answer |

The middle row is the control: the counter works for the failure it was built for, which is what
makes the third row a gap in the same tool rather than a missing feature.

## Reproducing it

The module is this repository's own `assets/fto_bmi`; the ledger here is the one the RM31 trial
wrote. Nothing is fetched and nothing is written.

```sh
R=$(mktemp -d)
cp -r assets/fto_bmi "$R/m" && mkdir -p "$R/m/logs/trace"
cp assets/trace_ledger_bad_byte/2026-11-16-lead.jsonl "$R/m/logs/trace/"
# clean: answers
# then interrupt an append mid-character, as a crash or a full disk does:
printf '{"kind":"note","text":"caf\xc3\n' >> "$R/m/logs/trace/2026-11-16-lead.jsonl"
# now trace_module raises
```

Then `trace_module(spec_dir="$R/m")` before and after the `printf`.

## Why this input is real

The ledger is append-only and written by the host hook while a module is authored. An append that
a crash, a kill or a full disk cuts mid-character leaves exactly this file. The damaged line is the
newest one, so the loss lands on the session that was writing it.

## The ledger travels

Measured in the same round: a compile of this directory (offline, 0.48.60) writes
`logs/trace/2026-11-16-lead.jsonl` into the artifact beside the parquets, and `manifest.logs[]`
carries it with its sha256 and size. So the damaged file need not be one this machine wrote — a
consumer who downloads a module and traces it reads whatever the author's machine appended last.

## What it does not settle

Only `trace_module` reads this ledger (`trace.read_ledger`'s two callers are both behind that one
tool), so the blast radius here is one tool, measured rather than assumed.
