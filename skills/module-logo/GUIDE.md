---
name: module-logo
description: >-
  Give a module its picture: the logo a catalog card and a report show beside its title. Covers
  when to make one and when to leave the existing one alone, the prompt an image generator gets,
  which host can draw it (Codex can, Claude Code cannot), placing the file with `place_logo`, and
  replacing the logo of a version already published without spending a version.
  Triggers: "logo", "icon", "report icon", "module picture", "catalog card image", "make a logo",
  "the card has no picture", "nanobanana", "amend the logo".
---

# module-logo — the module's picture

A logo is optional. A module without one is complete and publishes; the catalog and just-dna-lite
show the `display.icon` and `display.color` from `module_spec.yaml` instead. A logo is what makes a
card and a report row recognisable at a glance, and it is cheap to change later: it sits outside
`content_signature` and `artifact.digest`, so placing, swapping or removing one never moves the
module's identity, never un-closes it, and never needs a new version. The mechanics (which file
names count, what the compiler hashes, what the registry renames) are in
[`references/logo.md`](../module-tables/references/logo.md).

## When

- **The module has no logo:** make one once its title and description are settled (after
  [`module-start`](../module-start/GUIDE.md) wrote the spec), any time before or after publishing.
  Never hold a compile or a publish for it.
- **It has one:** keep it. Make a new one only when the author asks, or when the module's topic
  changed so far that the picture no longer fits. `place_logo` refuses to replace without
  `replace=true` and a `reason` saying which.
- **Making one fails** (no generator on this host, the author declines, the generator errors): say so
  in one line and carry on. Nothing downstream needs it.

## The prompt

Write one vivid visual description that reflects the module's health or genetics theme, its dominant
colour (`display.color`) and its key symbolism. **The icon must fill the entire frame edge to edge,
with no whitespace or margins**: it is shown as a tiny thumbnail, 20 to 48 px, where a margin leaves
a speck in the middle of the slot. Ask for a square image, a flat vector style, and no words or
letters (text does not survive a thumbnail, and generators misspell it). The worked example, as
just-dna-lite's module-creator agent has used it:

> A glowing double helix wrapped around a heart filling the entire frame edge-to-edge, deep purple
> and teal gradient, flat vector style, no background whitespace, no margins.

**The prompt carries the theme and nothing else.** It leaves the machine for the image service and
it goes into `logs/authoring.log`, which publishes. Never put the author's name, a path, spec text,
a row, a genotype or a sample in it.

The `just-dna-seq/*` logos in the production catalog (read 2026-12-21) share an older family look: a circular
ring in the module's colour, a small rainbow-helix medallion breaking the ring at the top right, and
the title inside the ring, on a transparent 10:9 canvas. An author who asks for a logo that matches
that family gets the badge prompt in [`references/logo.md`](../module-tables/references/logo.md)
(*A prompt that reproduces it*) instead of the one above; the title text it asks for is the one
place words belong.

## Who draws it

- **Codex:** draw it with the built-in image generation tool (`image_gen`). It saves under
  `$CODEX_HOME/generated_images/`; pass that file, or the copy you put in the workspace, to
  `place_logo`. Measured on Codex CLI 0.179 through `codex exec`: a 1254 x 1254 RGB PNG of about
  1.7 MB, with a transparent background only when the prompt asks for one.
- **Claude Code:** it cannot generate images. Give the author the prompt, verbatim, and ask them to
  make a square image with any generator they use and tell you where they saved it. If they would
  rather not, stop there: the icon fallback is fine. **Do not substitute a picture drawn in code**
  (an SVG, a matplotlib figure): a logo must be a raster PNG or JPEG, and a diagram is not what was
  asked for.
- **An image the author already has** (their own artwork, a lab mark) is placed the same way. Whose
  artwork it is, the module records nowhere; ask before placing someone else's.

Look at the image before placing it. One with a white or coloured margin around a small mark goes
back to the generator with the "edge to edge, no margins" line made stronger: `place_logo` checks the
bytes and the size and does not crop.

## Placing it

`place_logo(spec_dir, image_path, made_by, prompt)` reads the bytes (a PNG or a JPEG, whatever the
file is called), writes `logo.png` (or `logo.jpg` for a JPEG) beside `module_spec.yaml`, keeps
exactly one logo spelling, captures a logo it replaces outside the spec directory first, and logs the
move. `made_by` names the tool or the person who drew it. Read its `warnings`: a picture that is not
square, tiny, heavy (over 1 MiB, downloaded by every card for a 48 px slot) or a JPEG is worth a
second look; none of them refuses. The next compile ships it as `manifest.logo`.

Do not copy the file in by hand. Nothing else checks that the bytes are an image, and a second
spelling (`logo.jpeg` beside `logo.png`) silently wins at compile time.

## A version already published

`registry_amend_version(logo_path=...)` replaces the logo of a published version with no new version
and no change to its digest; the registry stores it as `logo.<ext>` whatever the file was called. It
is a registry write: token-gated, and on the polygon (`target="test"`) unless the author explicitly
asks for the production catalog, in a namespace their token owns. Amend the version the catalog
shows (`latest_version` on its card); a later upgrade of that version carries the logo forward. Read
the card back afterwards: its `logo_url` should name the file and serve the bytes you placed.
