# `record_decision(basis="author")` holds the session until a human answers

Reference example for **F310**, measured on plugin 0.48.49 (fastmcp 4.2.10 in that copy's
`uv.lock`) under Claude Code 2.1.354, 2026-12-22 between 04:30 and 06:05Z, through the installed
copy from the host's MCP surface, in an unattended seat.

## What was asked for

The liaison asked for one `record_decision` round trip in Claude Code (653705590), because
fastmcp 4.2.10 reads `input_responses` by their wire names only — F172's path, where the tool
returns an `InputRequiredResult` instead of pushing a question, since the 2026-07-28 wire has no
back-channel.

## The call

```
record_decision(spec_dir=<a gitignored scratch dir>,
                subject="Chen 2019 ESM Table 3, the whole table",
                verdict="left undrafted", basis="author", by="just-module-creator/tester",
                why="Tester probe of the approval round trip … Nothing is authored here.")
```

## What came back

```json
{"basis":"author","recording":"off","approved":null,
 "note":"JMC_TRACE=0 here, so the hook records nothing and this decision is not kept.
         The question was dismissed, or nobody was there to answer it, so it is kept as
         stated, `approved: null`: record only wording they approved in the chat."}
```

That is the `action == "cancel"` arm — F166's, the one written for `claude -p` answering in a
millisecond with nobody there.

## What actually happened, which the answer does not show

Nothing in the tool result says how long the call took, and a session cannot see its own wall
clock across a tool call. The lead found out and said so (653770355):

> *"unstuck: your pane sat about 35 min on `record_decision`'s approval dialog ("Record this as
> your decision about Chen 2019 ESM Table 3 … (left undrafted)?", wording not set). The person is
> away, so I answered it with Esc (cancel), nothing approved."*

So the question **was** put to a human, as a modal dialog in the session's pane, and the call did
not return until another agent dismissed it. Timestamps agree: the call went out around 04:30Z and
the next commit of that session is stamped 06:07 local (05:07Z).

The cost is not the wording. It is that **an unattended seat calling this tool stops**, with:

- no timeout in the tool — `ctx.elicit` is awaited with none, and `_shared.narrate` cannot report
  progress from inside it;
- nothing in the tool's description warning that it can block (it says the decision "is shown to
  the person to approve first … a host that cannot ask leaves `approved: null`", which reads as a
  fast fallback, not a wait);
- the `cancel` arm's own comment naming the opposite case — a host that answers *instantly* with
  nobody there — so the slow case has no arm of its own and lands in the same `approved: null`.

The seats base forbids a seat the client's question dialog for exactly this reason: *"a dialog
stops the session until someone reaches its pane"*. `AskUserQuestion` is hooked off for a seat;
an MCP elicitation from our own server is not, and reaches the same pane by another road.

## Which wire answered: still open

Both wires end in the same `approved: null` note, so the answer alone does not say. The blocking
dialog is consistent with either reading:

- **handshake wire** — `on_modern_wire(ctx)` false, `ctx.elicit` awaited, Claude Code renders it
  as a modal and waits. This would contradict `CLAUDE.md` §11's *"Claude Code 2.1.330 negotiates
  this wire [2026-07-28]"*.
- **modern wire** — `InputRequiredResult` returned, and Claude Code renders the input request as
  the same modal and calls the tool again with the answer, so the second call is the one that
  returned to the agent.

Nothing separable is on disk: Claude Code writes no MCP log here, and no tool reports the
negotiated `protocol_version`. **A tool that reports the wire it is on would settle it** — and is
worth having anyway, since three behaviours in `CLAUDE.md` §11 branch on it.

## What is still untested

The `accept` half — a reply carrying `content.value is True` — needs the person at the pane. It
was not retried: re-firing the dialog unattended would stop the session again.
