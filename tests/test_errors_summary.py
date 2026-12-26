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

import pytest
from conftest import REFERENCE_EXAMPLES, offline_settings, routed_settings
from fastmcp.exceptions import ToolError
from just_dna_format.vocab import VALID_ERROR_CODES
from just_dna_registry import RegistryError
from just_dna_registry.models.api import ValidationReport

from just_module_creator.settings import Settings
from just_module_creator.targets import refusal_codes, refusal_codes_note
from just_module_creator.tools import proxy, registry
from just_module_creator.tools.registry import _preflight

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


#: A refusal as the registry's router writes one (`api/routers/publish.py`): the four fixed keys,
#: plus the service's `extra`, which since 0.44 holds `errors_summary` for an invalid spec.
_REFUSAL_422 = {
    "error": "invalid_spec",
    "errors": ["the module states taxon 9615, but GRCh38 is a build of 9606"],
    "warnings": [],
    "info": [],
    "errors_summary": {_CODE: 1},
}


def test_the_registry_preflight_carries_errors_summary() -> None:
    """Registry 0.44: `/validate` and `/check`'s `validation` count `errors` by code."""
    report = ValidationReport(
        valid=False, strict=True, errors=_REFUSAL_422["errors"], errors_summary={_CODE: 1}
    )
    out = _preflight(
        report,
        spec_dir="/tmp/spec",
        namespace="test-sheep",
        name="hfe",
        target="test",
        registry_url="https://module-polygon.just-dna.life",
    )
    assert out.errors_summary == {_CODE: 1}
    assert sum(out.errors_summary.values()) == len(out.errors)
    # A report that never carried the field (a server before 0.44) is not reported, not `{}`.
    older = ValidationReport(valid=False, strict=True, errors=_REFUSAL_422["errors"])
    assert "errors_summary" not in older.model_fields_set and older.errors_summary == {}
    unreported = _preflight(
        older,
        spec_dir="/tmp/spec",
        namespace="test-sheep",
        name="hfe",
        target="test",
        registry_url="https://module-polygon.just-dna.life",
    )
    assert unreported.errors_summary is None


async def test_a_refused_publish_names_its_codes(make_client, monkeypatch, tmp_path) -> None:
    """A publish's 422 carries `errors_summary`; it reaches the result and the message."""

    class _Refuses:
        def is_published(self, spec, *, namespace=None, name=None):
            return []

        def publish(self, *args, **kwargs):
            raise RegistryError(422, _REFUSAL_422)

    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: _Refuses())
    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    # A spec our local strict validate passes, so the refusal is the registry's own.
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    args = {"namespace": "test-sheep", "name": "hfe_hemochromatosis", "version": "1.0.0",
            "spec_dir": str(spec), "target": "test"}
    async with make_client(settings=settings) as client:
        result = (await client.call_tool("registry_publish", args)).data
    assert result.success is False, result.message
    assert "refused the publish" in result.message, result.message
    assert result.data["errors_summary"] == {_CODE: 1}
    assert f"`{_CODE}` x1" in result.message


def test_a_refusal_without_a_summary_is_not_reported_not_empty() -> None:
    assert refusal_codes(RegistryError(503, "maintenance")) is None
    assert refusal_codes(RegistryError(422, {"error": "invalid_spec", "errors": []})) is None
    assert refusal_codes_note(None) == ""


async def test_a_refused_derive_names_its_codes(make_client, monkeypatch, tmp_path) -> None:
    """`/derived`'s 422 for an invalid spec carries the same `errors_summary`."""

    class _Refuses:
        def derived(self, *args, **kwargs):
            raise RegistryError(422, _REFUSAL_422)

    monkeypatch.setattr(proxy, "client_for", lambda *a, **kw: _Refuses())
    spec = _refused(tmp_path)
    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    async with make_client(settings) as client:
        with pytest.raises(ToolError) as refused:
            await client.call_tool(
                "remote_derive",
                {"spec_dir": str(spec), "namespace": "test-sheep", "name": "test_hfe"},
            )
    assert "invalid_spec" in str(refused.value), "the instrument: the instance's refusal"
    assert f"`{_CODE}` x1" in str(refused.value)
