"""`verify_artifact` hashes what the manifest records, and says what it could not (F244, F245).

The subject is the HFE reference example compiled here, then laid out the way
`registry_download` lays a module out: the artifact beside its authored inputs, readme and
derived sidecars. Every file name comes from the manifest the compile wrote.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import pytest
from conftest import REFERENCE_EXAMPLES

HFE = REFERENCE_EXAMPLES / "hfe_hemochromatosis"


@pytest.fixture
async def out(client, tmp_path: Path) -> Path:
    spec = tmp_path / "hfe"
    shutil.copytree(HFE, spec)
    target = tmp_path / "out"
    result = await client.call_tool(
        "compile_module", {"spec_dir": str(spec), "output_dir": str(target), "strict": False}
    )
    assert result.data.success, result.data
    manifest = json.loads((target / "manifest.json").read_text())
    names = [e["name"] for part in ("inputs", "derived") for e in manifest.get(part) or []]
    if manifest.get("readme"):
        names.append(manifest["readme"]["name"])
    assert "variants.csv" in names and "README.md" in names  # the instrument
    for name in names:
        if (spec / name).is_file():
            (target / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(spec / name, target / name)
    return target


async def _verify(client, out: Path, **extra) -> Any:
    return (await client.call_tool("verify_artifact", {"module_dir": str(out), **extra})).data


async def test_the_untouched_download_verifies_and_names_what_it_hashed(client, out: Path) -> None:
    result = await _verify(client, out)
    assert result.verified, result.message
    assert any(part.startswith("inputs (") for part in result.checked)
    assert "readme" in result.checked
    assert "inputs" not in result.not_checked
    assert "identity" in result.not_checked
    assert result.signature_checked is False


@pytest.mark.parametrize(
    ("name", "edit"),
    [
        ("variants.csv", lambda t: t.replace(",risk", ",protective", 1)),
        ("README.md", lambda t: t + "\nClinically validated for diagnosis.\n"),
        ("resolution.csv", lambda t: t.replace("resolved", "Resolved", 1)),
    ],
)
async def test_a_tampered_input_readme_or_sidecar_does_not_verify(
    client, out: Path, name: str, edit
) -> None:
    """F244: each of these verified on 0.48.36; only the parquet set was re-hashed."""
    path = out / name
    text = path.read_text(encoding="utf-8")
    changed = edit(text)
    assert changed != text
    path.write_text(changed, encoding="utf-8")
    result = await _verify(client, out)
    assert result.verified is False
    assert name in result.message


async def test_one_deleted_input_does_not_verify(client, out: Path) -> None:
    (out / "studies.csv").unlink()
    result = await _verify(client, out)
    assert result.verified is False
    assert "studies.csv" in result.message


async def test_a_local_compile_says_its_inputs_were_not_checked(client, out: Path) -> None:
    """A compile's own output holds no inputs; that is said, never read as a pass over them."""
    manifest = json.loads((out / "manifest.json").read_text())
    for entry in manifest["inputs"]:
        (out / entry["name"]).unlink()
    result = await _verify(client, out)
    assert result.verified, result.message
    assert "inputs" in result.not_checked
    assert not any(part.startswith("inputs (") for part in result.checked)


async def test_a_key_on_an_unsigned_manifest_compares_nothing(client, out: Path) -> None:
    """F245: `signature_checked` said a key was passed, not that a signature was compared."""
    assert json.loads((out / "manifest.json").read_text()).get("signature") is None
    keyed = await _verify(client, out, public_key="MCowBQYDK2VwAyEA")
    assert keyed.verified is False and keyed.signature_checked is False
    assert "no signature" in keyed.message
    empty = await _verify(client, out, public_key="")
    assert empty.verified is True and empty.signature_checked is False


async def test_a_hash_failure_with_a_key_never_reaches_the_signature(client, out: Path) -> None:
    parquet = next(out.glob("*.parquet"))
    data = bytearray(parquet.read_bytes())
    data[len(data) // 2] ^= 0xFF
    parquet.write_bytes(bytes(data))
    result = await _verify(client, out, public_key="MCowBQYDK2VwAyEA")
    assert result.verified is False and result.signature_checked is False
    assert parquet.name in result.message


def _flip_a_parquet_byte(out: Path) -> Path:
    parquet = next(out.glob("*.parquet"))
    data = bytearray(parquet.read_bytes())
    data[len(data) // 2] ^= 0xFF
    parquet.write_bytes(bytes(data))
    return parquet


async def test_a_parquet_failure_lists_nothing_after_it_as_checked(client, out: Path) -> None:
    """F250: upstream stops at the first mismatch, the parquet, before any other file.

    On 0.48.37 `checked` was read off the directory before the call, so it listed the
    inputs, the sidecars and the readme beside a failure that hashed none of them, and a
    reader who repaired the parquet took a tampered README as verified.
    """
    parquet = _flip_a_parquet_byte(out)
    readme = out / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8") + "\nEdited.\n", encoding="utf-8")
    result = await _verify(client, out)
    assert result.verified is False
    assert parquet.name in result.message
    assert any(part.startswith("artifact files") for part in result.checked)
    assert "readme" not in result.checked
    assert not any(part.startswith(("inputs (", "derived (")) for part in result.checked)
    for part in ("readme", "inputs", "derived"):
        assert "not reached" in result.not_checked[part], part


async def test_every_tampered_part_is_named_when_the_artifact_holds(client, out: Path) -> None:
    """Past the artifact, each part is hashed on its own, so a second bad file is named too."""
    readme = out / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8") + "\nEdited.\n", encoding="utf-8")
    variants = out / "variants.csv"
    text = variants.read_text(encoding="utf-8")
    variants.write_text(text.replace(",risk", ",protective", 1), encoding="utf-8")
    result = await _verify(client, out)
    assert result.verified is False
    assert "README.md" in result.message and "variants.csv" in result.message
    assert "readme" in result.checked
    assert any(part.startswith("inputs (") for part in result.checked)


async def test_every_tampered_sidecar_of_one_part_is_named(client, out: Path) -> None:
    """F254: upstream stops at the first bad file of a part, so on 0.48.38 three tampered
    sidecars named only the first, while `checked` said the part was hashed whole."""
    manifest = json.loads((out / "manifest.json").read_text())
    present = [e["name"] for e in manifest["derived"] if (out / e["name"]).is_file()]
    assert len(present) >= 2, present  # the instrument: two sidecars to tamper
    for name in present:
        (out / name).write_bytes((out / name).read_bytes() + b"\r\n")
    result = await _verify(client, out)
    assert result.verified is False
    for name in present:
        assert name in result.message, name


async def test_a_bad_input_does_not_hide_a_missing_one(client, out: Path) -> None:
    """F254: a tampered variants.csv beside a deleted studies.csv named variants.csv only."""
    assert (out / "studies.csv").is_file()
    (out / "studies.csv").unlink()
    variants = out / "variants.csv"
    text = variants.read_text(encoding="utf-8")
    variants.write_text(text.replace(",risk", ",protective", 1), encoding="utf-8")
    result = await _verify(client, out)
    assert result.verified is False
    assert "variants.csv" in result.message and "studies.csv" in result.message
