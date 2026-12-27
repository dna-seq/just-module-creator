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

## 2026-12-27: the 409 arm was reached, and it holds

The window this file predicted ("it becomes exercisable at the next format minor, during the window where one
instance has upgraded and the other has not") opened today. Run 18:35–18:40Z by the tester on the installed
0.48.66, own stdio server, `answers_0_48_66.json`.

| | registry | just-dna-format |
|---|---|---|
| polygon | 0.45.0 | 0.15.0 |
| production | 0.44.1 | **0.14.2** |
| this plugin | client 0.45.0 | **0.15.0** |

A *minor* skew at last, so `assert_compatible`'s major.minor read refuses — and on an instance where this seat
holds **no token**, which turned out not to matter: the refusal is reachable through `registry_download`, a
catalog read that needs no credential.

`registry_download(target="prod", …)` on a real published module (`just-dna-seq/coronary@2.4.17`) answers
`success: false` and:

> HTTP 409: just-dna-format contract mismatch: server 0.14.2, client 0.15.0. … **This is the instance, not your
> module, and it is not an outage: a retry gets the same answer.** … Nothing about the spec will change the answer
> and recompiling will not either. The instance serves just-dna-format 0.14.2; this plugin runs 0.15.0. **The
> instance is behind**: its operator upgrades it, or the registry is driven from a checkout pinned to 0.14.2. **An
> author has nothing to change.**

Every clause issue #18 asked for is there: not an outage, both formats named, which side is behind. Two more that
were not asked for and are worth keeping — that recompiling will not help, and that the author has nothing to do.

Checked beside it:

- **The refusal writes nothing.** The destination directory is empty afterwards, so the "verification happens as
  part of the download" claim holds for this failure too.
- **Reads keep working, as the health message says they do.** `registry_search(target="prod")` answered normally
  under the same skew (38 modules, 303 versions).
- **`registry_health(target="prod")` names it before anything is spent**: `status: "ok"` with
  `contract_compatible: false`, `server_format: "0.14.2"`, `client_format: "0.15.0"` and a `contract_note` saying
  publish, validate, check and download refuse while reads continue. `status` alone would have read as healthy —
  `contract_compatible` is the field, as CLAUDE.md says.
- **`registry_validate(target="prod")` with no token refuses on our side first**, three-valued and clean:
  `valid: null`, `verdict_unavailable: "no_registry_token"`, `unchecked: ["nothing was checked: no registry token
  is available for this instance."]`. Nothing collapsed to `false`. Its `next_step` offers the token route and does
  not know about the skew — true of the call, which never reached the instance; `registry_health` is what names it.

Not filed as a finding: the wording is what was asked for, and better.

### And the other direction, which is the one an author meets

Same evening, 19:50Z, `answers_0_48_66_reverse.json`. The 0.48.65 copy still in the plugin cache runs client
format **0.14.1**; the polygon now serves **0.15.0**, and that is the instance where this seat holds a token. So
the arm with a credential, and the arm a consumer who has not updated meets today, are the same run.

`registry_check(target="test")` on `assets/fto_bmi` raises, and the body is the one above with its last clause
**flipped**:

> … The instance serves just-dna-format 0.15.0; this plugin runs 0.14.1. **The plugin is behind: update it to a
> release on 0.15 (reinstall the plugin, then start a new session or reload plugins).**

*"An author has nothing to change"* is correctly **absent** here and replaced by the repair, which is what shows
the sentence is computed per direction rather than appended to every mismatch. `registry_health(target="test")`
from the same copy reports `contract_compatible: false`, `server_format: "0.15.0"`, `client_format: "0.14.1"`,
and reads keep working (74 modules, 659 versions) exactly as it says they do.

## 2026-12-27, ~21:00Z — the instance-behind arm is no longer reproducible

The person moved **production to registry 0.45.0 / format 0.15.0** at 21:08 CET, ahead of the 5 January
default (the registry's correspondence seat, `agent-chat>registry releases`). Re-measured on the installed
0.48.67 minutes later:

- `registry_health(target="prod")` → `status: "ok"`, **`contract_compatible: true`**, `server_format` and
  `client_format` both `0.15.0`, `contract_note: null`.
- `registry_download(target="prod", just-dna-seq/coronary@2.4.18)` — the call that returned the full 409 and
  left the destination empty — now **downloads and verifies** 15 files.

So the refusal wording recorded in `answers_0_48_66.json` is the record of the 0.44.1 / 0.14.2 era on that
instance; it is not a live reproduction any more. **The plugin-behind direction is unaffected** and still
reproducible: the 0.48.65 copy in the plugin cache (client 0.14.1) against the 0.15 polygon, where it was measured. Against production it is untried.
