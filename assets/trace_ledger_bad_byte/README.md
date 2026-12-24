# `trace_module` and a ledger write cut mid-character — F328

What this breaks on the old behaviour: **an append our own hook cut mid-character takes the whole
answer**, in a tool whose report already has a state for a line it cannot use, and which upstream's
compiler handles on the same file by naming it.

`TraceReport.unreadable_lines` is described as *"Ledger lines that did not parse; never skipped
silently."* `trace.read_ledger` reads each ledger with `path.read_text("utf-8")`, strict, so a line
whose bytes do not decode is not counted, not skipped and not reported — `trace_module` raises and
the join over every authored row is lost.

## Why this input is our own writer's

`tracehook` appends each event as `json.dumps(event, ensure_ascii=False) + "\n"`. Not escaped: a
`record_decision` whose `why` carries a β, a m², an en dash or an accented name puts raw multi-byte
characters in the line. A crash, a kill or a full disk during that one `write` leaves the line cut
wherever it had got to.

## One interrupted write, two outcomes

Plugin 0.48.60 (installed copy), own stdio server, offline, 2026-12-24 23:10-23:25Z. The appended
event is a real-shaped `decision` whose `why` reads *"Per-allele effect reported as β = 0.39 kg/m²;
kept as the module's weight."* Answers in `answers_0_48_60.json`.

| the last append | `unreadable_lines` | the call |
|---|---|---|
| completed | 0 | answers, 3 decisions |
| cut in the line's ASCII head | **1** | answers, the rest intact |
| cut inside the β | — | **raises**: `'utf-8' codec can't decode byte 0xce in position 2870` |

The middle row is the control and it is the same crash. A cut append is exactly the failure the
counter was built for; it only costs the whole report when the cut lands mid-character.

## Two other readers of the same byte

- **Upstream's compiler**, on that directory, succeeds with `log_file_not_shipped`:
  *"logs/trace/2026-11-16-lead.jsonl does not ship with the module: it is not UTF-8 text (the first
  byte that does not decode is at offset 2870)."* — the file, the reason and the offset.
- **This repository's `logscan`** reads a log with `errors="replace"` and a comment saying why.

Ours raises, naming no file, no module and no remedy.

## What the compile settles

A **clean** ledger travels: it is written into the artifact beside the parquets, `manifest.logs[]`
carries its sha256 and size, and `trace_module` reads an artifact directory. A **damaged** one does
not: the compile drops it and `manifest.logs[]` is empty. So the damaged file stays on the machine
that wrote it — which is why this is low, and also why it bites: the author who crashed mid-append
is the one who loses the trace.

## Reproducing it

The module is this repository's own `assets/fto_bmi`; the ledger here is the one the RM31 trial
wrote. Nothing is fetched and nothing is written outside the scratch directory.

```python
import json, pathlib, shutil
R = pathlib.Path("/tmp/f328"); src = pathlib.Path("assets/fto_bmi")
led = pathlib.Path("assets/trace_ledger_bad_byte/2026-11-16-lead.jsonl").read_bytes()
event = {"v": 1, "t": "2026-11-16T19:24:05Z", "kind": "decision", "by": "agent:claude-opus-5-5",
         "witness": "declared", "subject": "rsid:rs1421085", "verdict": "used",
         "why": "Per-allele effect reported as \u03b2 = 0.39 kg/m\u00b2; kept as the module's weight.",
         "anchors": []}
line = (json.dumps(event, ensure_ascii=False) + "\n").encode("utf-8")  # exactly tracehook's write
cut = line[: line.index("\u03b2".encode()) + 1]                        # the write stopped inside the beta
for name, extra in (("whole", line), ("cut", cut), ("cut_ascii", line[:60])):
    d = R / name; shutil.copytree(src, d); (d / "logs" / "trace").mkdir(parents=True)
    (d / "logs" / "trace" / "2026-11-16-lead.jsonl").write_bytes(led + extra)
```

Then `trace_module(spec_dir=...)` on each, and `compile_module` on `cut` for the compiler's reading.

## What it does not settle

Only `trace_module` reads this ledger (`trace.read_ledger`'s two callers are both behind that one
tool), so the blast radius is one tool, measured rather than assumed.
