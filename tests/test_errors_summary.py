"""RM378 (compiler 0.14): validate, compile and close carry upstream's `errors_summary`.

Each refusal crosses our boundary as a plain string, which loses the code its emission site gave
it, so the count by code is the only way an agent can switch on a refusal rather than a phrase.
The refusal is real: the HFE reference module, stating the dog's taxon on its GRCh38 build, which
the compiler refuses as `species_disagrees_with_build`. The vocabulary checked against is the
format's own `VALID_ERROR_CODES`, not a literal typed here.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from conftest import REFERENCE_EXAMPLES, offline_settings
from just_dna_format.vocab import VALID_ERROR_CODES

_CODE = "species_disagrees_with_build"


def _refused(tmp_path: Path) -> Path:
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    yaml = spec / "module_spec.yaml"
    text = yaml.read_text(encoding="utf-8")
    assert "species: 9606" in text, "the instrument: the module states its species"
    yaml.write_text(text.replace("species: 9606", "species: 9615"), encoding="utf-8")
    return spec


def _accounted(report) -> None:
    assert report.errors, "the instrument: the call refused"
    assert _CODE in VALID_ERROR_CODES
    assert report.errors_summary.get(_CODE) == 1, report.errors_summary
    assert set(report.errors_summary) <= VALID_ERROR_CODES
    assert sum(report.errors_summary.values()) == len(report.errors)


async def test_validate_compile_and_close_count_their_refusals_by_code(
    make_client, tmp_path
) -> None:
    spec = _refused(tmp_path)
    async with make_client(offline_settings()) as client:
        validated = (
            await client.call_tool("validate_module", {"spec_dir": str(spec), "strict": False})
        ).data
        compiled = (
            await client.call_tool(
                "compile_module",
                {"spec_dir": str(spec), "output_dir": str(tmp_path / "out"), "strict": False},
            )
        ).data
        closed = (await client.call_tool("close_module", {"spec_dir": str(spec)})).data
    assert validated.valid is False and compiled.success is False and closed.closed is False
    for report in (validated, compiled, closed):
        _accounted(report)
