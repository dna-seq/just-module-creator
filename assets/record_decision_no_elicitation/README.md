# `record_decision`'s approval question on 0.48.70, measured on both wires

fastmcp **4.2.12** (new in plugin 0.48.70) refuses to put a question to a client that did not declare it
can answer one. `record_decision(basis="author")` is the one tool here that asks: an `author` decision is
shown to the person to approve, and the docstring promises that *"a host that cannot ask leaves
`approved: null`, kept as stated"*. This asset measures that promise twice: against a client that
declares nothing, and against the host this plugin ships to.

## The library wire: a client that declares nothing is not asked

Run 2026-12-29, 05:35Z, plugin **0.48.70** (installed consumer copy), own stdio server. The probe client
(`data/interim/call.py`) sends `"capabilities": {}` at `initialize`, so it is exactly the client the new
fastmcp refuses to ask. Answers: `answers_0_48_70.json`.

| arm | answer |
|---|---|
| `basis="author"` | `approved: null`, `waited_s: null`, and the note *"**This host cannot show the wording to the person from inside a tool, so it is kept as stated, `approved: null`**: record only wording they approved in the chat."* No hang, no raised error. |
| `basis="recalled"` (control) | `approved: null`, `waited_s: null`, note *"Kept as a stated reason and labelled so; it never counts as evidence."* — **without** the host-cannot-ask sentence |

The control is what makes the first arm mean something. Both return `approved: null`, so a run that
silently took the no-question path would look identical in that field; the extra sentence is the evidence
that the `author` arm reached the question and degraded with a reason, rather than never asking. Could
this check have failed? Yes — had the refusal propagated, the call would have raised or hung, and had the
arm skipped the question, the two notes would read the same.

## The Claude Code wire: the question reaches the person, by the F172 branch

Run 2026-12-29, 17:47:25Z to 17:49:15Z, same plugin **0.48.70**, this time through **Claude Code 2.1.358's
own server** — the session was started after october's 17:27Z boot, so its server process is the installed
0.48.70 and not an older one. Answers: `answers_host_wire_0_48_70.json`.

| arm | answer |
|---|---|
| `basis="recalled"` (control) | `approved: null`, `waited_s: null` — the question path never entered |
| `basis="author"` | **`approved: true`, `waited_s: 78.385`** — the question was put to the person at the pane, who accepted it |

So the docstring's promise holds on this host in its *other* direction: the host **can** show the wording,
the person answered, and the answer came back as an approval. Neither arm carries the
"this host cannot show the wording" sentence that the library arm above carries, which is the control that
the `author` arm really reached the question rather than skipping it.

**Which branch ran — and the mistake this asset exists to stop the next reader repeating.** The code asks
twice: `can_ask` (does the client declare elicitation?) and then `on_modern_wire(ctx)` (is this the
sessionless 2026-07-28 wire, where `ctx.elicit` raises and a tool must instead return an
`InputRequiredResult` for the host to re-call — F172). Claude Code 2.1.358 is **on** that wire, so the
**F172 branch ran**, and this is the first end-to-end measurement of it on the host it was written for.

I first read it the other way round, from the host's own MCP log, kept here as `host_wire_mcp_log.json`:

```
17:47:57.416Z  Calling MCP tool: record_decision
17:47:57.495Z  Received elicitation request: mode=form fields=["value"]
17:48:27.416Z  Tool 'record_decision' still running (30s elapsed)
17:48:57.418Z  Tool 'record_decision' still running (60s elapsed)
17:49:15.360Z  Elicitation response: action=accept mode=form fields=["value"]
17:49:15.826Z  Tool 'record_decision' completed successfully in 1m 18s
```

One `Calling MCP tool` line, a server-to-client question 79 ms into it, one completion after 1m18s: that
looks like a call held open inside `await ctx.elicit`, and it is not. **Claude Code logs the question and
its own second request as one call**, and logs the `InputRequiredResult`'s embedded `ElicitRequest` as
`Received elicitation request`. `waited_s` is computed on the F172 branch too, from `request_state`, so it
does not tell the branches apart either.

**The reading that does settle it** is in the same file, eight minutes earlier, at the handshake:

```
17:39:35  "protocolEra":"modern","negotiatedProtocolVersion":"2026-07-28"
```

`mcp_types.version.MODERN_PROTOCOL_VERSIONS` is `['2026-07-28']`, so `on_modern_wire(ctx)` was `True`.
The lesson, now in `CLAUDE.md` §11: **a host's log vocabulary is the host's, not the wire's** — a line
naming a server-to-client message is not evidence the server sent one on that call. Read
`negotiatedProtocolVersion`, never the call lines. Could the first reading have failed? It could, and did:
the discriminator was never checked against anything, only the arms were.

## What does not follow

`auth.session_state_persists` still refuses on this wire, so `authenticate` does **not** store a token
here. An earlier version of this asset derived the opposite from the wrong branch.

## What it broke, and what it did not (F342)

**It broke nothing in the product, and nothing in `CLAUDE.md`.** §11 records that Claude Code negotiates
the 2026-07-28 wire, and it still does on 2.1.358 — F342 was filed on a misreading of the host's call log
and is withdrawn in that claim (`docs/previous_issues.md`). What the id keeps is the log-reading rule
above, which §11 now carries in place (`44d5435c`).

What this asset does settle, which nothing had before:

1. **The F172 `InputRequiredResult` branch works end to end on the shipping host.** It was live code with
   no measurement behind it; now there is one, 78.4 s long.
2. **An `author` decision stated in Claude Code is a real question to a real person, and the call waits
   with no timeout.** The docstring's *"nothing in this server times it out: with nobody at the session,
   do not state an `author` decision"* is live advice on this host: the host printed "still running" at
   30 s and 60 s and held.

## Still not measured

**The handshake wire's own `ctx.elicit` path.** The library arm stops at `can_ask`, and Claude Code takes
the F172 branch, so the `else` arm that calls `ctx.elicit` — and with it `CancelledElicitation`,
`AcceptedElicitation` and the `MCPError` failure note — is reached by neither client here. A client on an
older protocol version that declares elicitation would reach it.

**A `decline` and a dismissal.** Only `accept` with a yes was answered. `approved: false` and the
dismissal note (F166, F310, F314) are unexercised on this host, and both cost a person's attention to
produce, so they wait for a run where someone is deliberately at the pane for them.

## One difference between the two runs that is not the wire

The library arms came back `recording: "hook"`; both host arms came back `recording: "off"`. That is this
repository's own `.claude/settings.json`, which sets `JMC_TRACE=0` for every session started here, not a
property of the host. Read the `recording` field as the environment's answer, not the wire's.
