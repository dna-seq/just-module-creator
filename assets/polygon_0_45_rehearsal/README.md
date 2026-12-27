# v0.48.66: a polygon check and publish work again, on registry 0.45 and the 0.15 contract

The polygon refused every 0.14 plugin from ~17:5x UTC on 2026-12-27; v0.48.66 raised our floors to just-dna 0.15
and registry 0.45. The lead asked for an independent check and publish from the shipped surface. Run 18:44–18:47Z
by the tester on the installed 0.48.66 (the consumer copy in the plugin cache), own stdio server, polygon only.
Answers in `answers_0_48_66.json`.

## The subject, and why it changed twice

First attempt: `assets/reference_examples/hfe_hemochromatosis`, copied out and renamed `test_hfe_0_48_66`. The dry
run came back `valid: true`, `verdict: false`, with one blocking line:

> identical authored data is already published under another name, as `test-sheep/test_hfe_hemochromatosis@0.1.0`
> — a publish would 409 `duplicate_content`, and on production that claim is permanent (a yank does not release
> it). The polygon's publish counts only versions your own account published, which this answer does not tell
> apart.

So the content claim is caught **before** the publish, and it names its own blind spot. Retitling the module and
rewriting its description did not move `content_signature` (`sha256:44ad4449…` both times): the claim is over the
authored **data**, not the spec's prose, which is what stops the same rows being published twice under new names.

Second subject, published: `assets/reference_examples/hirisplex` renamed `test_hirisplex_0_48_66` — a **model**
module (`model_terms.csv`, 104 rows, no variants table), so the publish path is exercised on something other than
a variants module.

## What the three calls answered

- **`registry_check`** — `valid: true`, `verdict: true`, `blocking: []`, 1.0 s. Warnings kept their edges: VRS
  identity covers 45/46 alleles ("anything keying on the VA sees only the covered fraction"), and the module
  records no closure. `non_blocking` carries the 46th allele with the reason and the rule — *"a reason that names
  the registry's own reference is its limit, not your row's"*. `next_step`: *"The dry run found nothing blocking.
  Read `non_blocking` and `unchecked` before publishing anyway — a clean verdict is not a claim that the module is
  good."* That sentence is the determinism-is-not-correctness line doing its job at the point of decision.
- **`registry_publish`** — `test-sheep/test_hirisplex_0_48_66@0.1.0`, `content_signature`
  `sha256:3aa26a2bc3ab…`, **identical to the dry run's**, so the pre-flight measured the thing that was published.
  The message says it was a rehearsal, gives the page URL, and names `registry_delete_version` as the way to free
  the data again. `published.json` was written beside the spec.
- **`registry_get_module`** read back — `latest_version: "0.1.0"`, `compile_success: true`, both digests matching
  the publish, `species: {species: 9606, name: null, source: "stated"}`.

No finding. The rehearsal stays on the polygon as `test-sheep/test_hirisplex_0_48_66@0.1.0`; it is `test_`-prefixed
on both halves, so `purge-test-data` collects it.
