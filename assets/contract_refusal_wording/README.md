# v0.48.55's contract-refusal wording: not exercisable here, and what was measured instead

0.48.55 carries issue #18's second ask: a `just-dna-format` contract refusal says it is not an outage, names
both formats, and says which side is behind. The lead asked for a live probe. Run 2026-12-23 22:00-22:10Z by
the tester on the installed 0.48.55, own stdio server.

## The 409 arm cannot be reached from this machine today

`instance_note` (`targets.py`) adds that sentence when the failure is a `VersionMismatchError`, or when the
exception carries a server format at all. A registry serves one `just-dna-format` contract and refuses a client
on a different 0.x minor — so the arm needs an instance on another minor than ours. There is none:
`/api/v1/version` on both reads `format 0.13.0`, `compiler 0.13.0`, `registry 0.42.0`, and we install 0.13.0.
Nothing an author can pass changes the contract the client announces, so no route from our surface produces the
refusal. It becomes exercisable at the next format minor, during the window where one instance has upgraded and
the other has not — the state that gave us the 0.39.3-against-0.12.x skew earlier this month.

## The sibling arm of the same function was reachable, and holds

`instance_note`'s second arm answers a `ModeMismatchError`. Pointing `JMC_REGISTRY_TEST_URL` at the production
URL and asking `registry_health(target="test")` gives, live:

> ok, registry 0.42.0. MISMATCH: you asked for 'test' and it reports 'prod'. Writes will refuse before spending
> anything; fix the configured URL.

with `mode: "prod"`, `target: "test"`, `mode_matches_target: false` and `registry_url` naming the real one. That
is the guard working, and it names the repair.

## One thing to weigh, not filed as a finding

In that same misdirected state, catalog **reads** answer normally. `registry_search(query="fto",
target="test")` returned production's answer with `target: "test"` beside the production `registry_url`, and its
`next_step` advised *"Retry with group=\"test\" to list those instead; on the polygon that is usually…"* — the
polygon named over an answer production gave. `registry_get_module` likewise answered without comment.

Not filed, on balance: the state is a misconfigured URL of the author's own, `registry_health` exists for
exactly this and announces it in capital letters, and the health message says plainly that it is *writes* that
refuse. The read's own `registry_url` field carries the truth. Recorded here because the next person to wonder
whether reads are guarded should not have to re-run it.
