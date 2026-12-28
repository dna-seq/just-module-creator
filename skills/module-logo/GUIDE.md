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

**The default is the catalog's badge** (the person, 2026-12-22, desk #927: "A: 1"), so a new logo sits
beside the `just-dna-seq/*` logos already in the production catalog as one family: a ring in the
module's colour (`display.color`), a small rainbow-helix medallion breaking the ring at the top right,
one simple illustration of the theme in the upper half, the short title in the lower half, everything
outside the ring transparent, a 10:9 canvas. The prompt to fill in is
[`references/logo.md`](../module-tables/references/logo.md) (*A prompt that reproduces it*). Where the
generator takes an input image (Codex's does), attach one of the catalog's badges and ask for "exactly
the family style of the attached reference image": that is how the 17 drafts of 2026-12-21 were drawn.

What the choice costs, said to an author who asks: at 20 to 28 px, the size just-dna-lite's report
shows, the title words cannot be read, and the logo reads as a coloured ring around a small picture.
Keep the title to a word or two so it at least survives the catalog card.

**An author who asks for just-dna-lite's look instead** gets its edge-to-edge prompt: one vivid
description of the theme, its colour and its symbolism, the icon filling the frame with no margins, a
square image, flat vector, no words. Its worked example:

> A glowing double helix wrapped around a heart filling the entire frame edge-to-edge, deep purple
> and teal gradient, flat vector style, no background whitespace, no margins.

**The prompt carries the theme and nothing else.** It leaves the machine for the image service and
it goes into `logs/authoring.log`, which publishes. Never put the author's name, a path, spec text,
a row, a genotype or a sample in it.

The title inside the badge is the one place words belong; the illustration itself carries none.

## Who draws it

- **Codex:** draw it with the built-in image generation tool (`image_gen`). It saves under
  `$CODEX_HOME/generated_images/`; pass that file, or the copy you put in the workspace, to
  `place_logo`. Measured on Codex CLI 0.179 through `codex exec`: a 1254 x 1254 RGB PNG of about
  1.7 MB, with a transparent background only when the prompt asks for one.
- **Claude Code:** it cannot generate images. Give the author the prompt, verbatim, and ask them to
  make the image with any generator they use and tell you where they saved it. If they would
  rather not, stop there: the icon fallback is fine. **Do not substitute a picture drawn in code**
  (an SVG, a matplotlib figure): a logo must be a raster PNG or JPEG, and a diagram is not what was
  asked for.
- **An image the author already has** (their own artwork, a lab mark) is placed the same way. Whose
  artwork it is, the module records nowhere; ask before placing someone else's.

Look at the image before placing it. A badge with an opaque background behind the ring, or any
picture with a wide margin around a small mark, goes back to the generator with that line of the
prompt made stronger (the badge's "everything outside the large circle is fully transparent", the
edge-to-edge prompt's "no margins"): `place_logo` checks the bytes and the size and does not crop.

## Placing it

`place_logo(spec_dir, image_path, made_by, prompt)` reads the bytes (a PNG or a JPEG, whatever the
file is called), writes `logo.png` (or `logo.jpg` for a JPEG) beside `module_spec.yaml`, keeps
exactly one logo spelling, captures a logo it replaces outside the spec directory first, and logs the
move. `made_by` names the tool or the person who drew it. Read its `warnings`: a picture that is not
square, tiny, heavy (over 1 MiB, downloaded by every card for a 48 px slot) or a JPEG is worth a
second look; none of them refuses. The next compile ships it as `manifest.logo`.

Do not copy the file in by hand. Neither a compile nor a publish checks that the bytes are an image, and a second
spelling (`logo.jpeg` beside `logo.png`) silently wins at compile time.

## A version already published

`registry_amend_version(logo_path=...)` replaces the logo of a published version with no new version
and no change to its digest; the registry stores it as `logo.<ext>`, keeping your file's extension. It reads
the bytes as `place_logo` does: anything but a PNG or a JPEG, or a file
whose extension says the other format, is refused before a request goes out. It
is a registry write: token-gated, and on the polygon (`target="test"`) unless the author explicitly
asks for the production catalog, in a namespace their token owns. Amend the version the catalog
shows (`latest_version` on its card); a later upgrade of that version carries the logo forward. Read
the card back afterwards: its `logo_url` should name the file and serve the bytes you placed.
