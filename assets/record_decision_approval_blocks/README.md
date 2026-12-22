# The wire test reads false on the modern wire, and `record_decision` held the session 35m 23s

Reference example for **F310**, measured on plugin 0.48.49 (fastmcp 4.2.10 in that copy's
`uv.lock`) under Claude Code 2.1.354, 2026-12-22 04:26:46-05:02:09Z, through the installed copy
from the host's MCP surface, in an unattended seat.

## What was asked for

The liaison asked for one `record_decision` round trip in Claude Code (653705590), because fastmcp
4.2.10 reads `input_responses` by their wire names only — F172's path, where the tool returns an
`InputRequiredResult` instead of pushing a question, since the 2026-07-28 wire has no
back-channel.

## The call, and what came back

```
record_decision(spec_dir=<a gitignored scratch dir>,
                subject="Chen 2019 ESM Table 3, the whole table",
                verdict="left undrafted", basis="author", by="just-module-creator/tester", …)
```

```json
{"basis":"author","recording":"off","approved":null,
 "note":"… The question was dismissed, or nobody was there to answer it, so it is kept as
         stated, `approved: null` …"}
```

That is the `action == "cancel"` arm — F166's, written for `claude -p` answering in a millisecond
with nobody there.

## What it cost, from the host's own log

Claude Code does keep an MCP log, one directory per server:
`~/.cache/claude-cli-nodejs/-data-sources-just-module-creator/mcp-logs-plugin-just-module-creator-just-module-creator/`.
Its lines for this call:

```
04:26:46.091Z  Calling MCP tool: record_decision
04:26:46.145Z  Received elicitation request: mode=form fields=["value"]
04:27:16.092Z  Tool 'record_decision' still running (30s elapsed)
               … one line every 30 seconds, 2100s …
05:02:09.710Z  Tool 'record_decision' completed successfully in 35m 23s
```

It ended because the lead found the pane and answered Esc (653770355). The tool answer carries no
sign of any of it, and a session cannot see its own wall clock across a tool call — the log is the
only first-hand witness, which is why it is named here rather than paraphrased.

## The root cause, which the same log settles

**One call, one completion, no second call.** An `InputRequiredResult` would have returned at once
and been followed by a second `record_decision` carrying the answer. There is no second call, so
the tool awaited `ctx.elicit` inside — the `not on_modern_wire(ctx)` arm.

**But the connection is modern.** `MODERN_PROTOCOL_VERSIONS` is exactly `('2026-07-28',)`
(`mcp_types.version`, read from the installed copy), and every one of the 103 negotiation lines in
that log directory — today's four included — reads `connected on 2026-07-28`. So

```python
def on_modern_wire(ctx: Context) -> bool:
    rc = ctx.request_context
    return rc is not None and rc.protocol_version in MODERN_PROTOCOL_VERSIONS
```

returned **false on a connection that is modern**. The log names the likely cause in the same
line:

> *"stdio server rejected initialize after the version negotiation probe timed out, then answered a
> second server/discover on the same process; connected on 2026-07-28 without restarting it"*

Initialize never completed on that process, so nothing populated `request_context.protocol_version`
for the requests after it. How the host gets there is the host's business; what is ours is a wire
test that answers from a field a skipped initialize leaves unset, treating "unknown" as "legacy"
with no fallback.

## Why that matters twice

1. **F172's non-blocking path never runs on this host.** It is written, tested and correct, and the
   tool falls instead to the arm whose wait nothing bounds. An unattended seat stops until a human
   reaches its pane — the thing the seats base forbids a seat the client's dialog for.
2. **The token-storage refusal is gated on the same test.** `auth.session_state_persists` opens with
   `if not on_modern_wire(ctx): return True`. On this very connection — 2026-07-28, stdio, no
   session id, so a stored token is gone by the next call — it answers **true**, and the refusal
   written so the server never reports "a success the next call cannot find" does not fire.
   **Derived from the code path, not exercised**: no token was stored, and authenticating to watch
   one vanish is not something to do unattended.

## What this does not claim

The `accept` half — a reply carrying `content.value is True` — is untested; it needs the person at
the pane. Nothing here says the wording of the question is wrong, or that `approved: null` was the
wrong outcome for a dismissal: it is the right outcome, reached down a path that should not have
been taken, after a wait nothing reported.
