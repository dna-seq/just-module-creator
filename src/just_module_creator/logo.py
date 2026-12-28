"""A module's logo, read from the image's own bytes (RM164).

Nothing upstream opens a logo: the compiler checks the file name's extension against
`manifest.LOGO_EXTENSIONS` and hashes the bytes, and the registry's `amend_logo` checks the
name too. A text file named `logo.png` compiles, hashes and publishes. So the one honest check
this layer can add before a logo travels is whether the bytes are the image the name says.

Standard library only, on purpose. -lite's agno step trimmed the white border with Pillow; we
carry no image library (a hard dependency costs every install's cold start, `launch.py`), and
the trim was a no-op on a coloured field and destroyed alpha anyway (`module-tables`'
`references/logo.md`). The prompt asks for an image that fills its frame instead, and an image
with a margin goes back to the generator.
"""

from __future__ import annotations

import hashlib
import struct
from dataclasses import dataclass
from pathlib import Path

from just_dna_format.manifest import LOGO_EXTENSIONS

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
JPEG_SIGNATURE = b"\xff\xd8\xff"

#: PNG colour types that carry an alpha channel (greyscale+alpha, RGBA).
PNG_ALPHA_TYPES = frozenset({4, 6})

#: JPEG start-of-frame markers, the ones whose segment carries the image's size.
JPEG_SOF = frozenset({0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF})

#: Markers with no length field after them.
JPEG_STANDALONE = frozenset({0x01, *range(0xD0, 0xD8)})

#: Formats a generator may hand over that a logo cannot be, named so a refusal says which.
OTHER_SIGNATURES: tuple[tuple[bytes, str], ...] = (
    (b"GIF8", "GIF"),
    (b"BM", "BMP"),
    (b"%PDF", "PDF"),
)

#: The file names a spec directory may hold a logo under, in the compiler's discovery order
#: (first hit wins, so `jpeg` beats `jpg` beats `png`).
LOGO_NAMES = tuple(f"logo.{ext}" for ext in sorted(LOGO_EXTENSIONS))

#: Above this, every card that shows the logo downloads it at this size for a 20-48 px picture.
HEAVY_BYTES = 1024 * 1024

#: Below this on the short side, the picture is upscaled wherever it is shown larger than an icon.
SMALL_SIDE = 64

#: How far the long side may exceed the short one before the picture letterboxes noticeably.
ASPECT_SLACK = 1.25


@dataclass(frozen=True)
class ImageFacts:
    """What the bytes say. `kind` is `png` or `jpeg`; anything else is a refusal, never facts."""

    kind: str
    width: int
    height: int
    has_alpha: bool
    size: int
    sha256: str


class NotALogo(ValueError):
    """The bytes are not a PNG or a JPEG, or they are one whose header cannot be read."""


def describe(data: bytes) -> ImageFacts:
    """Read the format, the size and whether there is an alpha channel from the header."""
    if not data:
        raise NotALogo("The file is empty.")
    if data.startswith(PNG_SIGNATURE):
        width, height, alpha = _png_header(data)
        kind = "png"
    elif data.startswith(JPEG_SIGNATURE):
        width, height = _jpeg_header(data)
        alpha, kind = False, "jpeg"
    else:
        raise NotALogo(f"The bytes are {_other_kind(data)}, not a PNG or a JPEG.")
    return ImageFacts(
        kind=kind,
        width=width,
        height=height,
        has_alpha=alpha,
        size=len(data),
        sha256="sha256:" + hashlib.sha256(data).hexdigest(),
    )


def target_name(kind: str) -> str:
    """The name to write: `logo.png` for a PNG, and `logo.jpg` for a JPEG.

    Both are asked of `LOGO_EXTENSIONS`, so a future format change upstream refuses here instead
    of writing a name the compiler would reject at compile time.
    """
    ext = "png" if kind == "png" else "jpg"
    if ext not in LOGO_EXTENSIONS:
        raise NotALogo(f"`.{ext}` is not among the logo extensions upstream accepts now.")
    return f"logo.{ext}"


def name_fits(kind: str, name: str) -> bool:
    """Whether a file's extension is one a logo may have and says the format its bytes are."""
    ext = Path(name).suffix.lower().removeprefix(".")
    return ext in LOGO_EXTENSIONS and (ext == "png") == (kind == "png")


def existing_logos(spec_dir: Path) -> list[Path]:
    """Every logo spelling present, in discovery order: the first is the one a compile ships."""
    return [spec_dir / name for name in LOGO_NAMES if (spec_dir / name).is_file()]


def warnings_for(facts: ImageFacts) -> list[str]:
    """What is worth a second look before the picture travels. None of it refuses."""
    out: list[str] = []
    short, long_ = sorted((facts.width, facts.height))
    if long_ > short * ASPECT_SLACK:
        out.append(
            f"It is {facts.width} x {facts.height}: shown in a square slot it letterboxes, and the "
            "picture is small at thumbnail size. A square image fills the slot."
        )
    if short < SMALL_SIDE:
        out.append(
            f"The short side is {short} px; anywhere it shows larger than an icon it is upscaled "
            "and blurs."
        )
    if facts.size > HEAVY_BYTES:
        out.append(
            f"It weighs {facts.size // 1024} KiB, and every card that shows it downloads that for "
            "a 20-48 px picture. An export about 600 px on its long side, in the same shape, is "
            "plenty."
        )
    if facts.kind == "jpeg":
        out.append(
            "It is a JPEG: no transparency, and `logo.png` is the spelling every consumer probes "
            "first. A PNG export of the same image is the safer file."
        )
    return out


def _png_header(data: bytes) -> tuple[int, int, bool]:
    if len(data) < 33 or data[12:16] != b"IHDR":
        raise NotALogo("The PNG has no readable IHDR header.")
    width, height = struct.unpack(">II", data[16:24])
    colour_type = data[25]
    alpha = colour_type in PNG_ALPHA_TYPES or _png_has_trns(data)
    return width, height, alpha


def _png_has_trns(data: bytes) -> bool:
    """A `tRNS` chunk before the image data gives a palette or a colour transparency."""
    offset = len(PNG_SIGNATURE)
    while offset + 8 <= len(data):
        (length,) = struct.unpack(">I", data[offset : offset + 4])
        name = data[offset + 4 : offset + 8]
        if name == b"tRNS":
            return True
        if name in (b"IDAT", b"IEND"):
            return False
        offset += 12 + length
    return False


def _jpeg_header(data: bytes) -> tuple[int, int]:
    offset = 2
    while offset + 4 <= len(data):
        if data[offset] != 0xFF:
            break
        marker = data[offset + 1]
        if marker == 0xFF:  # fill byte
            offset += 1
            continue
        if marker in JPEG_STANDALONE:
            offset += 2
            continue
        (length,) = struct.unpack(">H", data[offset + 2 : offset + 4])
        if marker in JPEG_SOF and offset + 9 <= len(data):
            height, width = struct.unpack(">HH", data[offset + 5 : offset + 9])
            return width, height
        if marker == 0xDA:  # start of scan: no frame header came first
            break
        offset += 2 + length
    raise NotALogo("The JPEG has no readable frame header.")


def _other_kind(data: bytes) -> str:
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "WebP"
    for signature, name in OTHER_SIGNATURES:
        if data.startswith(signature):
            return name
    head = data[:256].lstrip().lower()
    if head.startswith((b"<svg", b"<?xml")) and b"<svg" in data[:4096].lower():
        return "SVG (vector; a logo must be a raster PNG or JPEG)"
    return "not an image format a logo can be"
