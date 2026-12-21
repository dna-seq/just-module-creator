"""RM164: `place_logo` reads an image's bytes, keeps one logo spelling, and logs the move.

The images are built here the way any encoder writes them (PNG chunks with zlib, a JPEG's
markers by hand), not with the code under test, and the placed logo is checked against the
compiler's own hash of it in `manifest.logo`.
"""

from __future__ import annotations

import hashlib
import json
import shutil
import struct
import zlib
from pathlib import Path

import pytest
from conftest import offline_settings
from fastmcp.exceptions import ToolError

from just_module_creator import logo

MADE_BY = "Codex image_gen"
#: A reference example that compiles offline: it carries its own resolution.csv.
HFE = (
    Path(__file__).resolve().parent.parent / "assets" / "reference_examples" / "hfe_hemochromatosis"
)
PROMPT = "A double helix wrapped around a milk drop filling the entire frame edge-to-edge"


def _chunk(name: bytes, body: bytes) -> bytes:
    return struct.pack(">I", len(body)) + name + body + struct.pack(">I", zlib.crc32(name + body))


def png(width: int, height: int, *, alpha: bool = True) -> bytes:
    """A real, decodable PNG of one flat colour."""
    colour_type, pixel = (6, b"\x40\x80\xc0\xff") if alpha else (2, b"\x40\x80\xc0")
    raw = b"".join(b"\x00" + pixel * width for _ in range(height))
    header = struct.pack(">IIBBBBB", width, height, 8, colour_type, 0, 0, 0)
    return (
        logo.PNG_SIGNATURE
        + _chunk(b"IHDR", header)
        + _chunk(b"IDAT", zlib.compress(raw))
        + _chunk(b"IEND", b"")
    )


def jpeg(width: int, height: int) -> bytes:
    """A JPEG's leading markers: SOI, an APP0 segment, then a baseline frame header."""
    app0 = b"JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00"
    sof = struct.pack(">BHHB", 8, height, width, 3) + b"\x01\x22\x00\x02\x11\x01\x03\x11\x01"
    return (
        b"\xff\xd8"
        + b"\xff\xe0"
        + struct.pack(">H", len(app0) + 2)
        + app0
        + b"\xff\xc0"
        + struct.pack(">H", len(sof) + 2)
        + sof
    )


def _sha(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def _args(spec: Path, image: Path, **extra) -> dict:
    return {"spec_dir": str(spec), "image_path": str(image), "made_by": MADE_BY, **extra}


@pytest.fixture
def image(tmp_path: Path) -> Path:
    path = tmp_path / "generated" / "icon-v1.png"
    path.parent.mkdir()
    path.write_bytes(png(512, 512))
    return path


def test_the_header_is_read_from_the_bytes() -> None:
    facts = logo.describe(png(601, 542))
    assert (facts.kind, facts.width, facts.height, facts.has_alpha) == ("png", 601, 542, True)
    assert logo.describe(png(16, 16, alpha=False)).has_alpha is False
    assert (logo.describe(jpeg(640, 480)).width, logo.describe(jpeg(640, 480)).height) == (640, 480)
    with pytest.raises(logo.NotALogo, match="WebP"):
        logo.describe(b"RIFF\x00\x00\x00\x00WEBPVP8 ")
    with pytest.raises(logo.NotALogo, match="SVG"):
        logo.describe(b'<?xml version="1.0"?><svg xmlns="http://www.w3.org/2000/svg"></svg>')


async def test_an_image_is_placed_logged_and_shipped_by_a_compile(
    make_client, image: Path, tmp_path: Path
) -> None:
    spec_dir = tmp_path / "hfe"
    shutil.copytree(HFE, spec_dir)
    async with make_client(offline_settings()) as client:
        out = (await client.call_tool("place_logo", _args(spec_dir, image, prompt=PROMPT))).data
        assert out.refused is None
        assert out.placed == "logo.png"
        assert (spec_dir / "logo.png").read_bytes() == image.read_bytes()
        assert out.sha256 == _sha(image.read_bytes())
        assert (out.width, out.height, out.has_alpha) == (512, 512, True)

        line = (spec_dir / "logs" / "authoring.log").read_text().splitlines()[-1]
        assert f"logo logo.png {out.sha256}" in line and f"made_by={MADE_BY}" in line
        assert PROMPT in line
        assert str(tmp_path) not in line, "the log publishes: no path may go into it"

        built = (
            await client.call_tool(
                "compile_module",
                {"spec_dir": str(spec_dir), "output_dir": str(tmp_path / "out")},
            )
        ).data
    assert built.success, built
    manifest = json.loads((tmp_path / "out" / "manifest.json").read_text())
    assert manifest["logo"]["name"] == "logo.png"
    assert manifest["logo"]["sha256"] == out.sha256


async def test_an_existing_logo_stays_unless_replace_is_asked(
    make_client, spec_dir: Path, image: Path, tmp_path: Path
) -> None:
    old = png(64, 64)
    (spec_dir / "logo.png").write_bytes(old)
    async with make_client(offline_settings()) as client:
        kept = (await client.call_tool("place_logo", _args(spec_dir, image))).data
        assert kept.refused and "already has a logo" in kept.refused
        assert (spec_dir / "logo.png").read_bytes() == old

        with pytest.raises(ToolError, match="reason"):
            await client.call_tool("place_logo", _args(spec_dir, image, replace=True))

        new = (
            await client.call_tool(
                "place_logo",
                _args(spec_dir, image, replace=True, reason="the author asked for a new one"),
            )
        ).data
    assert new.placed == "logo.png" and new.replaced == ["logo.png"]
    assert (spec_dir / "logo.png").read_bytes() == image.read_bytes()
    capture = Path(new.captures[0])
    assert capture.read_bytes() == old
    assert spec_dir not in capture.parents, "the capture must never sit in the spec directory"
    line = (spec_dir / "logs" / "authoring.log").read_text().splitlines()[-1]
    assert f"replaced {_sha(old)}" in line


async def test_a_jpeg_replaces_both_spellings_and_leaves_one(
    make_client, spec_dir: Path, tmp_path: Path
) -> None:
    """Two spellings ship the jpeg silently; after a replace exactly one logo file remains."""
    (spec_dir / "logo.png").write_bytes(png(32, 32))
    (spec_dir / "logo.jpeg").write_bytes(jpeg(32, 32))
    photo = tmp_path / "photo.png"  # a JPEG under a PNG name: the bytes decide
    photo.write_bytes(jpeg(800, 400))
    async with make_client(offline_settings()) as client:
        refused = (await client.call_tool("place_logo", _args(spec_dir, photo))).data
        assert refused.present == ["logo.jpeg", "logo.png"]
        assert "a compile ships logo.jpeg" in refused.refused
        out = (
            await client.call_tool(
                "place_logo", _args(spec_dir, photo, replace=True, reason="the topic changed")
            )
        ).data
    assert out.placed == "logo.jpg" and out.kind == "jpeg"
    assert sorted(out.replaced) == ["logo.jpeg", "logo.png"]
    assert [p.name for p in logo.existing_logos(spec_dir)] == ["logo.jpg"]
    assert any("letterboxes" in w for w in out.warnings)
    assert any("JPEG" in w for w in out.warnings)


async def test_bytes_that_are_not_an_image_are_refused_whatever_the_name(
    make_client, spec_dir: Path, tmp_path: Path
) -> None:
    fake = tmp_path / "logo.png"
    fake.write_text("not a picture\n")
    async with make_client(offline_settings()) as client:
        out = (await client.call_tool("place_logo", _args(spec_dir, fake))).data
    assert out.refused and "not a PNG or a JPEG" in out.refused
    assert logo.existing_logos(spec_dir) == []
    assert not (spec_dir / "logs" / "authoring.log").exists()


async def test_the_same_image_again_writes_nothing(
    make_client, spec_dir: Path, image: Path
) -> None:
    async with make_client(offline_settings()) as client:
        await client.call_tool("place_logo", _args(spec_dir, image))
        before = (spec_dir / "logs" / "authoring.log").read_text()
        again = (await client.call_tool("place_logo", _args(spec_dir, image))).data
    assert again.refused is None and again.placed == "logo.png"
    assert (spec_dir / "logs" / "authoring.log").read_text() == before
