# A dismissal always says "a headless host does so at once", even after 35 minutes

Reference example for **F314**, measured on plugin 0.48.52 (the release that fixed F310),
2026-12-23 05:28-05:32Z, through the installed copy.

## How `waited_s` was measured without blocking anyone

F310's fix turns on the host echoing the server's `request_state` back with the answer. Nothing in
the suite can check that — its `modern_wire_answer` helper echoes the stamp itself — and the
obvious probe, calling `record_decision(basis="author")` in an attended session, is the one the
fix's own guidance warns against: the question holds the call until a person answers.

**A headless host answers at once** (F166), so it measures the echo with nobody blocked:

```
claude -p "Call record_decision once with … basis=author … and print its JSON result verbatim"
```

```json
{"basis":"author","recording":"off","approved":null,"waited_s":0.144,
 "note":"JMC_TRACE=0 here, so the hook records nothing and this decision is not kept.
         The question was dismissed (a headless host does so at once), so it is kept as
         stated, `approved: null`: record only wording they approved in the chat."}
```

**`waited_s` is 0.144, not null** — so Claude Code does echo `request_state`, and F310's fix works
on the real host, not only in the suite. That was the open half.

## What the same run shows is wrong

The parenthetical is a **fixed string**. `tools/authoring.py`, the `elif action == "cancel"` arm:

```python
note += (
    " The question was dismissed (a headless host does so at once), so it is kept as "
    "stated, `approved: null`: record only wording they approved in the chat."
)
```

Nothing there reads `waited_s`. Every dismissal gets the headless reading, including the one F310
was filed about: on 2026-12-22 a dismissal of this same question stood **35m 23s** in an attended
pane and ended with a person pressing Esc. That run reached this same arm — the arm is chosen by
`action == "cancel"`, not by how long the question stood — so under 0.48.52 it would now be
reported as something a headless host did at once.

The previous wording covered both: *"The question was dismissed, or nobody was there to answer
it."* Ambiguous, but never false. The new one is narrower and wrong in exactly the case the finding
was about.

## Why this is small

`waited_s` sits in the same answer and says 0.144 against 2123. A reader who checks it is not
misled, and the field exists precisely so the two can be told apart — the comment above the arm
says so: *"`waited_s` tells the two apart."* The prose simply does not do what the comment says the
pair does; it picks one reading and states it.

## What this does not claim

The fix is right and the mechanism works: the host echoes, the stamp is read, a zone-less or
future stamp is refused (`_seconds_since`, pinned by the suite). Nothing here says `approved: null`
is the wrong outcome for a dismissal, or that the 35-minute case should be a refusal. The claim is
about one parenthetical that reads a cause off a branch that does not carry it.

## Recheck on 0.48.53 (2026-12-23 16:49Z, installed copy, `claude -p`): fixed

The same call, the same headless host:

```json
{"spec_dir":"…/assets/fto_bmi","subject":"rs1421085","verdict":"kept","basis":"author",
 "recording":"off","approved":null,"waited_s":0.452,
 "note":"JMC_TRACE=0 here, so the hook records nothing and this decision is not kept.
         The question was dismissed after 0.452 s: a person closing it and a host with nobody
         there both answer so. It is kept as stated, `approved: null`: record only wording they
         approved in the chat."}
```

The parenthetical is gone. The sentence now reads the measured wait into itself (`after 0.452 s`), names **both**
causes, and draws no boundary between them — so the 35m 23s attended dismissal of 2026-12-22 would be reported as
"dismissed after 2123 s", with both readings open, which is what the branch can honestly say. The arm builds the
wait from `waited_s` and leaves it out when there is none.

Second measurement of the host echo, on a second release: `waited_s` is non-null again (0.452 against 0.144), so
Claude Code echoing `request_state` is not a one-off. 0.48.52's changelog line *"whether Claude Code echoes
`request_state` is not yet seen live"* is overtaken by these two runs.
