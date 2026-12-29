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

## The Claude Code wire: the question does reach the person, by the branch nobody expected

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

**Which branch ran, and why it matters.** The code asks twice: `can_ask` (does the client declare
elicitation?) and then `on_modern_wire(ctx)` (is this the sessionless 2026-07-28 wire, where `ctx.elicit`
raises and a tool must instead return an `InputRequiredResult` for the host to re-call — F172). Claude Code
took **the `ctx.elicit` branch**, which the code reaches only when `on_modern_wire(ctx)` is **False**. The
host's own MCP log settles it, kept here as `host_wire_mcp_log.json`:

```
17:47:57.416Z  Calling MCP tool: record_decision
17:47:57.495Z  Received elicitation request: mode=form fields=["value"]
17:48:27.416Z  Tool 'record_decision' still running (30s elapsed)
17:48:57.418Z  Tool 'record_decision' still running (60s elapsed)
17:49:15.360Z  Elicitation response: action=accept mode=form fields=["value"]
17:49:15.826Z  Tool 'record_decision' completed successfully in 1m 18s
```

One call, held open for 78 seconds with a server-to-client question out on the wire. The F172 branch would
look nothing like this: it returns at once, the host asks, and the host **calls the tool again** — two
`Calling MCP tool` lines and no elicitation request. Could this check have failed? Yes: a second call line,
or no elicitation request, would have shown the other branch, and a client declaring nothing would have
returned `approved: null` as the library arm does.

## What it broke on the recorded behaviour (F342)

`CLAUDE.md` §11 says clients "negotiate the sessionless 2026-07-28 wire by default" and that there "the
server cannot push a question (`ctx.elicit` raises), so a tool that asks returns an `InputRequiredResult`
… (`record_decision`, F172; **Claude Code 2.1.330 negotiates this wire**)". On **2.1.358** that is no longer
the host's wire: `ctx.elicit` ran and was answered. The product itself is not wrong — every one of its own
texts states the behaviour conditionally and the code branches on the live wire — but the workspace fact a
reader uses to decide what to build and what to test is stale, and it is stale in the direction that hides
a working feature.

Two things follow, and only the first is measured here:

1. **Measured.** An `author` decision stated in Claude Code is a real question to a real person, and the
   call holds until they answer. The docstring's warning — *"nothing in this server times it out: with
   nobody at the session, do not state an `author` decision"* — is live advice on this host, not a
   hypothetical: the host printed "still running" at 30 s and 60 s and waited.
2. **Derived, not measured.** `auth.session_state_persists` returns `True` by its first branch whenever
   `on_modern_wire(ctx)` is `False`, so `authenticate` on this host would now **store** a token for the
   session instead of refusing it (§11's F178 refusal). Measuring that means passing a token through a tool
   call, and this seat does not put a credential in a transcript; it is left derived and flagged.

## Still not measured by either wire

The **F172 `InputRequiredResult` branch itself**. Reaching it needs a client that both declares elicitation
*and* negotiates 2026-07-28. The probe runner declares nothing, so it stops at `can_ask`; Claude Code
declares elicitation but is not on that wire. Neither client measured here enters that branch, so nothing
in this asset says whether it works.

## One difference between the two runs that is not the wire

The library arms came back `recording: "hook"`; both host arms came back `recording: "off"`. That is this
repository's own `.claude/settings.json`, which sets `JMC_TRACE=0` for every session started here, not a
property of the host. Read the `recording` field as the environment's answer, not the wire's.
