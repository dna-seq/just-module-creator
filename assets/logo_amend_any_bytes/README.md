# A published card takes any bytes under a `.png` name: the logo's one byte check is on `place_logo`, not on the publish path

A reference example from the tester seat, 2026-12-28 14:27-14:36Z, plugin 0.48.68 (registry client 0.45.1),
installed consumer copy (`~/.claude/plugins/cache/just-dna/just-module-creator/0.48.68`), own stdio server,
unattended. `registry_amend_version(logo_path=…)` is the call `place_logo`'s `next_step` names at every
placement and nothing from this seat had ever run with a logo (the 2026-12-14 pass ran its refusals only,
`assets/subtitle_unseen_in_search_hfe`: *"Not tried: uploading a logo"*). Polygon only (`target="test"`), on
this seat's own rehearsal, and the card restored in the same sitting.

## Subject

`test-sheep/test_clawbio_pgx_cyp2c9@0.1.7`, published by this seat at 03:44:44Z the same day; before the probe
`logo_url: null` and `latest_manifest.logo: null`. The spec copy is `data/interim/logo_amend_0_48_68/spec`
(gitignored). The images are MX wallpapers: `/usr/share/backgrounds/mx-25-solarize.png` (1920x1200 RGBA,
37,410 bytes) and `/usr/share/backgrounds/bit-concrete.png` (1920x1080 RGBA, 8,686,512 bytes).

## Each claim, one call each, in order

| claim (docstring, skill or upstream doc) | call | result |
|---|---|---|
| `place_logo`: "A compile ships it … a published version takes it through `registry_amend_version(logo_path=...)`" | place the 37 KiB PNG, then amend 0.1.7 | both succeed; the amend echoes `logo {name: logo.png, sha256: 913f4896…, size: 37410}`, equal to the placed file |
| amend: "No version was spent; the artifact digest is unchanged" | `registry_get_module(test)` before and after | the only fields that moved are `logo_url`, `latest_manifest.logo` and `views`; 0.1.7 keeps `artifact_digest` 48ced811… and `content_signature` f6de9ac9…, both equal to the publish record |
| `logo.py`: over 1 MiB "every card that shows it downloads that for a 20-48 px picture"; "None of it refuses" | place the 8.5 MiB PNG with `replace=true` | warning *"It weighs 8482 KiB …"*, placed, logged; no refusal, as written |
| **unrun until now: is an oversized logo refused at publish?** | amend 0.1.7 with the 8,686,512-byte PNG | **accepted in 12 s**, echoed at its full size. There is no logo size limit: the registry's API reference names `422 invalid_logo` (bad extension) as the logo's only refusal, and `max_upload_bytes` (100 MiB) is the whole-upload bound |
| `place_logo`: "anything but a PNG or a JPEG is refused, whatever its name" | `place_logo` with 123 bytes of plain text named `not_an_image.png` | refused: *"The bytes are not an image format a logo can be, not a PNG or a JPEG. Nothing was written."* |
| `registry_amend_version`: "`logo_path` is an image file on this machine" | the same file, same call shape, to 0.1.7 | **success.** `latest_manifest.logo` becomes `{name: logo.png, sha256: 6e0868b9…, size: 123}` and `logo_url` serves it |
| upstream: the logo's refusal is `422 invalid_logo` (bad extension) | the same 123 bytes copied to `not_an_image.txt` | `HTTP 422 {'error': 'invalid_logo', …"logo must be one of ['jpeg', 'jpg', 'png'], got 'not_an_image.txt'"}`. Same bytes, same card: refused by its name, accepted by its name |
| `module-logo`: "Do not copy the file in by hand. Nothing else checks that the bytes are an image" | hand-copy the 123 bytes as `spec_junk/logo.png`, then `validate_module(strict)` and `compile_module(strict)` | holds as written: `valid: true` with no mention of the logo, compile succeeds, the artifact dir carries the 123-byte `logo.png` and `manifest.json` records `logo {name: logo.png, sha256: 6e0868b9…, size: 123}` |
| restore | place the 37 KiB PNG again, amend 0.1.7 | the card is back to `sha256: 913f4896…`, 37,410 bytes |

## What it found (F337, in `docs/dogfooding.md`)

The one check that reads a logo's bytes lives in `place_logo`, which writes to a directory on this machine.
The call that puts a picture on a **published** card, `registry_amend_version(logo_path=…)`, checks only
`logo.is_file()` and sends whatever it is named; the registry checks the file's extension and nothing else. So
a mis-pointed path — a README saved as `.png`, a PDF export, a half-written file — reaches a published card,
and both the tool and the registry answer success.

## Seen, not filed

- **No tool reads the served logo back.** `module-logo` ends *"Read the card back afterwards: its `logo_url`
  should name the file and serve the bytes you placed"*; the surface answers the first half (`logo_url`, and
  `latest_manifest.logo.sha256`, which did equal the placed file's digest every time here) and has nothing
  that fetches the bytes. Comparing the served bytes means leaving the tooling for `curl`, which is why it is
  written here rather than done.
- The amend does not move the module's `updated_at` (it did not in the 2026-12-14 pass either); the card's
  `views` counter moves on every `registry_get_module`.
- `place_logo`'s capture of a replaced logo went outside the spec directory each time
  (`~/.cache/just-module-creator/sidecar-captures/spec-…/logo/`), as on 0.48.67.

State after the probe: the card carries the 37,410-byte PNG; 0.1.7's digests are those of its publish.

## Rechecked on 0.48.69 — the fix holds, and one gap opened beside it

2026-12-28, 20:31–20:34 CET, plugin **0.48.69** (the release carrying F337's fix, `8ecf9931`), the
installed consumer copy, own stdio server per call, the same polygon version
`test-sheep/test_clawbio_pgx_cyp2c9@0.1.7`. Raw answers: `answers_0_48_69.json`.

| sent | answered on 0.48.68 | answered on 0.48.69 |
|---|---|---|
| 123 bytes of plain text named `not_an_image.png`, with a changelog in the same call | accepted; the card served the junk and `latest_manifest.logo` recorded it | *"The bytes are not an image format a logo can be, not a PNG or a JPEG. Nothing was sent; the card is unchanged."* **Refused before any request.** |
| the same bytes named `not_an_image.txt` | `HTTP 422 invalid_logo` — the registry, on the name | refused locally on the bytes, before the name is ever at issue |
| the card, read back after both | — | `logo.png`, sha `913f4896…`, 37,410 B, `updated_at` unmoved at `2026-12-28T03:44:43Z`, and **the changelog still `''`** — the changelog in a refused call stays unsent, as the fix claims |

So **F337 is closed on the shipped surface**, both halves of the claim met.

Two arms past the refusal, on the new warning for bytes whose name says the other format:

| sent | answered |
|---|---|
| a real PNG named `real_png_named.jpg` | success; message and `data.logo_warnings` carry *"The bytes are a PNG and the file is named real_png_named.jpg; the registry stores the logo under that extension. Rename it to match."* The card then served PNG bytes as `logo.jpg` |
| the same PNG named `real_png_named.txt` | `HTTP 422 … logo must be one of ['jpeg', 'jpg', 'png']`. The identical warning was computed and dropped: `logo_warnings` is attached inside the success branch only |

That is **F340**: the call that fails is the one whose author needed the sentence, and the local check
already holds the registry's answer — the accepted extensions are the fixed list its own refusal names.

The card was restored to `logo.png`, sha `913f4896…`, in the same sitting; `artifact_digest`
`sha256:48ced811…` and `content_signature` `sha256:f6de9ac9…` are unchanged from the publish throughout.

### The registry moved the same evening: 0.45.2 refuses the mismatch itself

The two arms above ran against registry **0.45.1**. By 21:00 CET both instances answered **0.45.2**
(`/api/v1/version`), which checks the bytes against the extension server-side. The liaison read that in
the tag and asked for the arm to be repeated; measured, on the same module and the same installed 0.48.69:

| sent | 0.45.1 (20:33 CET) | 0.45.2 (21:05 CET) |
|---|---|---|
| the real PNG named `real_png_named.jpg` | accepted; the card served PNG bytes as `logo.jpg`, with our *"rename it to match"* warning | `422 invalid_logo`: *"'real_png_named.jpg' is named as a .jpg image, but its bytes do not start as one"* |
| the same PNG named `real_png_named.txt` | `422 invalid_logo`: *"logo must be one of ['jpeg', 'jpg', 'png']"* | unchanged — a different check, with a different message |
| an aligned PNG named `.png` | accepted | accepted; no regression, and the card is back to `logo.png` |
| 123 bytes of text named `.png` | refused locally, before any request | unchanged |

This sharpens F340 rather than retiring it. Our mismatch warning is attached inside the success branch
only, and against 0.45.2 a mismatch can no longer succeed — so the sentence that names the repair is now
**unreachable text**, not merely lost on the failure path. `skills/module-logo/GUIDE.md`'s *"the registry
stores it as `logo.<ext>` whatever the file was called"* is now true only when the extension matches the
bytes.

### F340 closed on 0.48.70

2026-12-29, 05:30Z, installed copy, registry 0.45.2. Every mismatch is now refused locally and names the
repair, and the changelog passed in the same call still never lands.

| sent | answered |
|---|---|
| the real PNG named `real_png_named.jpg` | *"The bytes are a PNG and the file is named real_png_named.jpg, which the registry refuses: pass a copy named `logo.png`. Nothing was sent; the card is unchanged."* |
| the same PNG named `real_png_named.txt` | the same sentence — the case 0.48.69 did not warn about at all |
| 123 bytes of text named `.png` | *"The bytes are not an image format a logo can be…"*, unchanged |
| the card, read after all three | `logo.png`, sha `913f4896…`, `updated_at` unmoved, changelog still `''` |
| an aligned PNG named `.png` | accepted — the positive control, so the refusals are not a blanket one |

The warning that was unreachable text is gone: what used to be a sentence nobody could see is now the
refusal itself.
