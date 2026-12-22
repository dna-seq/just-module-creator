# An input-required question has no bound: 35m 23s, across the server being killed

Reference example for **F310**, measured on plugin 0.48.49 (fastmcp 4.2.10) under Claude Code
2.1.354, 2026-12-22 04:26:46-05:02:09Z, through the installed copy from the host's MCP surface, in
an unattended seat.

## What was asked for

The liaison asked for one `record_decision` round trip in Claude Code (653705590), because fastmcp
4.2.10 reads `input_responses` by their wire names only — F172's path, where a tool returning an
`InputRequiredResult` asks the question the 2026-07-28 wire gives no back-channel for.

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

Claude Code keeps an MCP log, one directory per server:
`~/.cache/claude-cli-nodejs/-data-sources-just-module-creator/mcp-logs-plugin-just-module-creator-just-module-creator/`.
Every call, its duration, the elicitation, and each connection's negotiated wire are in it.

```
04:26:46.091Z  Calling MCP tool: record_decision
04:26:46.145Z  Received elicitation request: mode=form fields=["value"]
               … "still running (Ns elapsed)" every 30 s …
04:50:05.052Z  Sending SIGINT to MCP server process          <- the 0.48.50 reload
04:50:05.152Z  SIGINT failed, sending SIGTERM to MCP server process
04:50:05.553Z  SIGTERM failed, sending SIGKILL to MCP server process
04:50:11.802Z  Successfully connected (transport: stdio) in 6748ms
05:02:09.445Z  Elicitation response: action=cancel mode=form fields=[]
05:02:09.710Z  Tool 'record_decision' completed successfully in 35m 23s
```

It ended because the lead found the pane and answered Esc (653770355). The tool answer carries no
sign of any of it.

## Who was holding the question

**The host, on the designed path.** `on_modern_wire(ctx)` read true, the tool returned its
`InputRequiredResult` promptly, and nothing in the server was waiting. Three checks:

1. **The protocol version is populated on this path.** The liaison reproduced this log's own line
   — *"stdio server rejected initialize after the version negotiation probe timed out … connected
   on 2026-07-28 without restarting it"* — with a slow-starting stdio server, and measured
   `request_context.protocol_version == "2026-07-28"` and fastmcp's `_is_modern_protocol()` true
   inside a tool. So the wire test is not reading an unset field.
2. **Claude Code logs an input-required round trip as one call.** `Calling` → elicitation → one
   `completed`, no second `Calling` line. The absence of a second line carries no information.
3. **The server was SIGKILLed mid-wait and the call still succeeded.** At 04:50:05 the host killed
   the process for the 0.48.50 reload; the completion came at 05:02:09. A tool awaiting
   `ctx.elicit` dies with its process. The answer reached a *different* process than the one that
   asked — harmless only because `record_decision` writes nothing and its own comment says *"Safe
   to run twice: this tool writes nothing."*

## What is actually wrong

1. **Nothing bounds the wait, and nothing in the server can.** Once the request is returned, the
   wait is the host's and lasts until a human acts. An unattended seat stops there. The seats base
   forbids a seat the client's question dialog for this reason; `AskUserQuestion` is hooked off for
   a seat, and an input-required result from our own server reaches the same pane by another road.
2. **The description does not warn.** It reads as a fast fallback for a host that cannot ask, not
   as a question whose answer may be a person's, much later.
3. **The `cancel` arm conflates a millisecond and half an hour.** The server cannot tell them
   apart — for part of this wait it was not running.

## What this does not claim

`on_modern_wire` is right and needs no fallback; `auth.session_state_persists`' token refusal does
fire on these connections. The `accept` half — a reply carrying `content.value is True` — is
untested and needs the person at the pane. `approved: null` was the correct outcome for a
dismissal; what is wrong is that the wait was unbounded, unreported, and indistinguishable
afterwards from nobody having been asked.

**Withdrawn, having been published first:** that the call blocked inside `ctx.elicit`, and that
`on_modern_wire` read false because a rejected `initialize` left `protocol_version` unset. Both
rested on reading "no second `Calling` line" as "no round trip".
