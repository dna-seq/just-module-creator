# `record_decision` when the client cannot be asked: the library half of 0.48.70

fastmcp **4.2.12** (new in plugin 0.48.70) refuses to put a question to a client that did not declare it
can answer one. `record_decision(basis="author")` is the one tool here that asks: an `author` decision is
shown to the person to approve, and the docstring promises that *"a host that cannot ask leaves
`approved: null`, kept as stated"*. This asset measures that promise against a client that declares
nothing.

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

## What is NOT measured here

**The Claude Code wire.** This is the library's behaviour towards a client that declares no elicitation;
it is not the host's. The session that ran this holds a plugin server started from **0.48.68** — a host
keeps the server process from the version that was installed when the session began, so a seat cannot
test a release's host surface from a session older than the release. The host round trip belongs to the
first session started after october's 2026-12-29 shutdown, and until then the claim stands measured on
one wire only.
