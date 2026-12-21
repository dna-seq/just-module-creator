"""0.12's prediction models through this server: the `scoring` block, and a class model end to end.

`metaprs_cad` binds a PGS Catalog score beside a local model; `hirisplex` is a multinomial class
model with no pgs.csv (eye colour from six SNPs). Both are upstream's reference examples, copied
from the tag `assets/reference_examples/README.md` names. The expected `scoring` block is read
from the `manifest.json` the compiler wrote, never computed here.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from conftest import REFERENCE_EXAMPLES, offline_settings
from just_dna_format.manifest import ModuleManifest


def _copy(tmp_path: Path, name: str) -> Path:
    spec = tmp_path / name
    shutil.copytree(REFERENCE_EXAMPLES / name, spec)
    return spec


async def _compile(client, spec: Path, out: Path):
    return (
        await client.call_tool(
            "compile_module", {"spec_dir": str(spec), "output_dir": str(out), "strict": True}
        )
    ).data


async def test_compile_reports_the_manifests_scoring_block(make_client, tmp_path: Path) -> None:
    """Gap 10 of the 0.12 ledger: the manifest gained `scoring` (RM542); the answer dropped it."""
    bound = _copy(tmp_path, "metaprs_cad")
    plain = _copy(tmp_path, "hfe_hemochromatosis")
    async with make_client(offline_settings()) as client:
        report = await _compile(client, bound, tmp_path / "out-cad")
        none = await _compile(client, plain, tmp_path / "out-hfe")

    assert report.success, report.errors
    written = json.loads((tmp_path / "out-cad" / "manifest.json").read_text())["scoring"]
    assert written["bound_models"], "the haystack: metaprs_cad binds a Catalog score"
    assert report.scoring == written
    [model] = report.scoring["bound_models"].values()
    assert model["pgs_id"] == "PGS002262"
    assert model["scoring_digest"].startswith("jdf1:")

    assert none.success, none.errors
    assert json.loads((tmp_path / "out-hfe" / "manifest.json").read_text()).get("scoring") is None
    assert none.scoring is None
    written_hfe = json.loads((tmp_path / "out-hfe" / "manifest.json").read_text())
    assert none.resolution_misses == written_hfe["compilation"].get("resolution_misses")


async def test_a_class_model_lints_validates_compiles_and_reverses(
    make_client, tmp_path: Path
) -> None:
    """Gap 11: no test ran a multinomial class model. HIrisPlex through validate, a strict
    compile and a reverse, whose content signature must match the authored spec's."""
    spec = _copy(tmp_path, "hirisplex")
    assert (spec / "model_terms.csv").is_file() and not (spec / "variants.csv").exists()
    async with make_client(offline_settings()) as client:
        checked = (
            await client.call_tool("validate_module", {"spec_dir": str(spec), "strict": True})
        ).data
        assert checked.valid, checked.errors
        built = await _compile(client, spec, tmp_path / "out")
        assert built.success, built.errors
        reversed_dir = tmp_path / "reversed"
        back = (
            await client.call_tool(
                "reverse_module",
                {"parquet_dir": str(tmp_path / "out"), "output_dir": str(reversed_dir)},
            )
        ).data
        assert back.success, back
        rebuilt = await _compile(client, reversed_dir, tmp_path / "out-again")

    manifest = ModuleManifest.model_validate_json((tmp_path / "out" / "manifest.json").read_text())
    assert built.content_signature == manifest.content_signature
    assert rebuilt.success, rebuilt.errors
    assert rebuilt.content_signature == built.content_signature
    assert (reversed_dir / "model_terms.csv").is_file()
