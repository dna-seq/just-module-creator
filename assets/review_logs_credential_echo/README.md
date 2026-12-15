# `review_logs` reprints a short credential line whole, and misses the key shapes an agent's log most likely holds

A reference example from the tester seat, 2026-12-14 between 22:19Z and 22:21Z (commit c5096c6), extra runs 22:26-22:28Z, plugin 0.48.33 (compiler 0.11.0), installed copy,
host MCP, unattended. `review_logs` had two mentions in the tester's notes. Run on two copies of the SHOX ACMG probe
module (`data/interim/r27_acmg`, whose `logs/authoring.log` is a real `record_override` log), with log lines planted
by hand. Every planted value is a dummy (`x`, `Q`, `Z` repeated, or a made-up word); no file here holds one, so the
shapes are described rather than quoted.

## Ground truth: what a compile ships

`review_logs` lists files through upstream's `discover_logs`, the same discovery `_collect_logs` runs at compile
(F159's fix). On the first copy it listed `aggregate.log` (top level), `logs/authoring.log`, `logs/run.log` and
`logs/transcript.jsonl`, 3,670 bytes. A best-effort `compile_module` of that copy (`data/interim/r48_logs_out`)
shipped exactly those four, the same sizes, in `manifest.json`'s `logs`. That half holds, exercised.

## What it flagged and what it did not

First copy, `logs/run.log`, one planted line each:

| planted shape | flagged |
|---|---|
| `api_key = probe` + 32 `Q` | yes, `credential_shaped`, **with the whole line in `detail`** |
| `sk-ant-api03-` + 40 `x` (an Anthropic API key's shape) | no |
| `key=` + 32 `Q` (a zuliprc line) | no |
| `hf_` + 36 `Z` (a Hugging Face token's shape) | no |
| `github_pat_11` + 40 `x` (a fine-grained GitHub token's shape) | no |
| `AKIA` + 16 `Q` (an AWS access key id's shape) | no |
| `~/.config/just-module-creator/.env` | no |
| a model id (`claude-opus-5-5`) | no (and nothing claims it would be) |

`logs/transcript.jsonl`: a `role: system` line of 1,714 characters ("You are Claude Code, an agent." and a repeated team
rule) was not flagged, since `very_long_line` starts at 2,000; the `/home/probe/uploads/...` path in the next line was.
`aggregate.log`'s `/data/sources/...` path was flagged.

Second copy (`data/interim/r48_logs2`), `logs/second.log`: `password: hunter2probeonly` was flagged with the line
reprinted whole in `detail`; `sk-ant-api03-` + 40 `x` and `sk-proj-` + 40 `x` (an OpenAI project key's shape) were not.

Third copy (`data/interim/r48_logs3`): `password: hunter2probeonly` followed by 150 `y` (177 characters) came back
with the password whole and the tail cut at 120 characters, so the cut is by position and never masks the match; a
2,500-character line was flagged `very_long_line`.

## What it found (F227, in `docs/dogfooding.md`)

1. **The redaction does not redact.** `logscan._redact`'s docstring: *"A flag that reprints a credential in full has
   copied it somewhere new, and this output is read by an agent whose transcript is itself kept."* It only cuts a
   line longer than 120 characters, so any credential on a line shorter than that comes back whole, and one at the head of a longer line
   comes back too: the cut is by position, never around the match.
2. **The `sk-` shape misses the keys it is shaped for.** `\bsk-[A-Za-z0-9]{16,}` needs sixteen alphanumerics right
   after `sk-`; Anthropic's and OpenAI's current keys put a hyphenated prefix there (`sk-ant-api03-`, `sk-proj-`), so
   neither matches. The other shapes listed above have no pattern at all.

The tool says an unflagged log "is not thereby approved", so the misses are not a broken promise on their own; the
first point is, and the second is a pattern that does not match what it was written for.

## Recheck on 0.48.34 (2026-12-15 01:26-01:31Z, installed copy, host MCP, unattended)

The three copies again. `r48_logs`: `api_key`, `sk-ant-api03-`, `hf_`, `github_pat_` and `AKIA` each flagged
`credential_shaped` with the value `‹withheld›` and the prefix kept. `r48_logs2`: the password and both `sk-`
shapes are withheld. `r48_logs3`: the password is withheld and the tail is cut at 120. `very_long_line` is unchanged.
**F227 holds fixed.**

One residual, by design and not filed: line 3 of `r48_logs/logs/run.log` (a timestamp, then `zuliprc key=` and a
dummy) is still not flagged. The zuliprc shape is anchored to a whole `key=<value>` line, and
`tests/test_logscan.py::test_the_word_key_in_prose_is_not_a_zuliprc_line` pins the other side of that trade. A copy
holding a real zuliprc's four lines (`data/interim/r54_logs_zulip`, dummy values) is flagged on its `key=` line,
`(zuliprc key), value withheld: key=‹withheld›`.
