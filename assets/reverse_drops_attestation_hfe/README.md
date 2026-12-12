# `reverse_module` round trip on a real module (HFE)

A tester probe of 2026-12-12 ~05:50Z, plugin 0.48.31 (just-dna-compiler 0.10.0), host MCP, run unattended. Module: a
copy of `assets/reference_examples/hfe_hemochromatosis`, which carries a `verification.json` with a closure and nine
check records.

## What it answered

1. `compile_module(r40_hfe_rev → r40_out)`: success, `content_signature sha256:44ad4449…`, `artifact_digest
   sha256:502dd75d…`, no closure warning; the manifest's `verification` holds the closure and the checks.
2. `reverse_module(r40_out → r40_reversed)`: *"Spec written to …"*, `next`: *"Compare `module_signature` on this
   and on the original spec."* Nothing else.
3. `module_signature` on both: identical (`sha256:44ad4449…`). The fixed point holds.
4. `compile_module(r40_reversed → r40_out2)`: same `artifact_digest` and `content_signature`; a new warning, *"This
   module records no closure"*; the manifest's `verification` is `null`. The reversed tree has no
   `verification.json` (and writes `licensing.csv` for `sources.csv`, upstream's preferred spelling).

Upstream's `reverse_module` logs the loss (`_verification_loss_notice`): *"The source artifact carries a verification
attestation (RM45) with a closure (RM73) and the reversed spec will carry neither: ... Re-run the enricher on %s to
re-attest, and close it yourself"*. Its comment: *"Losing a record of what was checked is acceptable; losing it
invisibly is the S16 silent-success shape."* That is a `logger.warning`; our tool's answer does not carry it.

## What it broke on

- **F212.** The tool answer drops upstream's verification-loss notice, so the agent sees only a matching
  signature and learns of the lost closure from a later compile warning, without the re-attest remedy.

The rest held: signatures match, and the recompile reproduces the original artifact digest with no network.
