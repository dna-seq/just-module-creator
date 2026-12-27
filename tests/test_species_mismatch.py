"""Registry 0.44's `422 species_mismatch`: a human-only pass asked of a module about a dog.

The refusal comes before anything runs and refunds the token. It is neither a spec that did not
validate (F326's gloss on `remote_derive`) nor an argument typo, so each route says which passes
to drop. The bodies are built by the producer itself: the registry's own species gate over the
module's `module_spec.yaml`, mapped to its 422 by the router's own `_publish_http_error`, then
raised as the `RegistryError` its client raises on a 422.
"""

from __future__ import annotations

import shutil
from collections.abc import Mapping
from pathlib import Path

import pytest
from conftest import REFERENCE_EXAMPLES, routed_settings
from fastmcp.exceptions import ToolError
from just_dna_registry import RegistryError
from just_dna_registry.api.routers.publish import _publish_http_error
from just_dna_registry.models.api import ValidationReport
from just_dna_registry.services import species_gate
from just_dna_registry.services.publish import PublishError

from just_module_creator.settings import Settings
from just_module_creator.tools import proxy, registry
from just_module_creator.tools.registry import _preflight

#: Upstream's species proof module (`reference_examples/fgf5_dog_long_hair/`), its spec's
#: identity alone: a dog on the dog assembly, stated as the format asks.
_DOG_SPEC = """schema_version: '1.0'
module:
  name: fgf5_dog_long_hair
  title: FGF5 long hair in dogs
  description: FGF5 variants behind the long coat in dogs.
  report_title: FGF5 long hair in dogs
genome_build: ROS_Cfam_1.0
species: 9615
"""


def _dog(tmp_path: Path) -> Path:
    (tmp_path / "module_spec.yaml").write_text(_DOG_SPEC)
    return tmp_path


def _refusal(asked: Mapping[str, tuple[str, ...]]) -> RegistryError:
    """The 422 the instance answers for `asked` on the dog module, as its client raises it."""
    with pytest.raises(PublishError) as raised:
        species_gate.refuse_other_species({"module_spec.yaml": _DOG_SPEC.encode()}, asked)
    http = _publish_http_error(raised.value)
    return RegistryError(http.status_code, http.detail)


async def test_remote_derive_says_which_passes_to_drop_not_that_the_spec_failed(
    monkeypatch, make_client, tmp_path
):
    refusal = _refusal(species_gate.derived_passes(["gwas"]))
    assert refusal.detail["error"] == "species_mismatch", "the instrument: the producer refused"

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            raise refusal

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    settings = routed_settings(test_api_key="mk_poly_stub", workspace=str(tmp_path))
    call = {
        "spec_dir": str(_dog(tmp_path)),
        "namespace": "test-sheep",
        "name": "test_fgf5_dog_long_hair",
        "passes": ["gwas"],
    }
    async with make_client(settings) as client:
        with pytest.raises(ToolError) as refused:
            await client.call_tool("remote_derive", call)
    text = str(refused.value)
    assert "species_mismatch" in text and "species 9615" in text, text
    assert "`gwas` cannot answer for it" in text and "without those `passes`" in text
    assert "did not validate" not in text and "registry_validate" not in text


async def test_registry_check_says_which_options_to_turn_off(monkeypatch, make_client, tmp_path):
    refusal = _refusal(
        {name: fns for name, fns in species_gate.CHECK_PASSES.items() if name == "frequencies"}
    )

    class _Stub:
        def check(self, namespace, name, spec_dir, **kwargs):
            raise refusal

    monkeypatch.setattr(registry, "client_for", lambda *_a, **_k: _Stub())
    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    args = {
        "namespace": "test-sheep",
        "name": "test_fgf5_dog_long_hair",
        "spec_dir": str(_dog(tmp_path)),
        "frequencies": True,
    }
    async with make_client(settings=settings) as client:
        with pytest.raises(ToolError) as refused:
            await client.call_tool("registry_check", args)
    text = str(refused.value)
    assert "`frequencies` cannot answer for it" in text, text
    assert "with those options off" in text


async def test_remote_draft_says_the_source_does_not_draft_for_the_organism(
    monkeypatch, make_client, tmp_path
):
    refusal = _refusal({"clinvar": species_gate.DRAFTERS["clinvar"]})

    class _Stub:
        def draft(self, spec_dir, **kwargs):
            raise refusal

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    async with make_client(routed_settings(test_api_key="mk_poly_stub")) as client:
        result = await client.call_tool(
            "remote_draft",
            {"spec_dir": str(_dog(tmp_path)), "source": "clinvar"},
            raise_on_error=False,
        )
    text = str(result.content)
    assert "`clinvar` cannot answer for it" in text and "author the rows instead" in text
    # The parameter gloss belongs to a 422 that names a parameter, which this one does not.
    assert "refusal rather than a dropped filter" not in text


#: The same dog on its assembly with no `species` line: registry 0.45's `species_unstated`.
_UNSTATED_SPEC = _DOG_SPEC.replace("species: 9615\n", "")


def _unstated(asked: Mapping[str, tuple[str, ...]]) -> RegistryError:
    """The instance's 422 for an animal build stating no species, raised as its client does."""
    assert "species:" not in _UNSTATED_SPEC
    with pytest.raises(PublishError) as raised:
        species_gate.refuse_other_species({"module_spec.yaml": _UNSTATED_SPEC.encode()}, asked)
    http = _publish_http_error(raised.value)
    return RegistryError(http.status_code, http.detail)


def _unstated_dir(tmp_path: Path) -> Path:
    (tmp_path / "module_spec.yaml").write_text(_UNSTATED_SPEC)
    return tmp_path


def _asks_for_the_line(text: str) -> None:
    assert "species_unstated" in text and "`species: 9615`" in text, text
    assert "ROS_Cfam_1.0" in text
    # Ours, not upstream's sentence (which also names the taxon): what was spent and what next.
    assert "asked no source and spent no token" in text and "and call again" in text, text
    assert "without those `passes`" not in text and "options off" not in text


async def test_an_unstated_species_asks_for_the_line_on_derive_check_and_draft(
    monkeypatch, make_client, tmp_path
):
    """Registry 0.45: an animal build with no `species` is refused on `/derived`, `/check` and
    `/drafts` before anything is charged; each route names the line to add, not a pass to drop."""
    refusal = _unstated(species_gate.derived_passes(["gwas"]))
    assert refusal.detail["error"] == "species_unstated", "the instrument: the producer refused"
    assert refusal.detail["species_to_state"] == 9615

    class _Stub:
        def derived(self, namespace, name, spec_dir, **kwargs):
            raise refusal

        def check(self, namespace, name, spec_dir, **kwargs):
            raise refusal

        def draft(self, spec_dir, **kwargs):
            raise refusal

    monkeypatch.setattr(proxy, "client_for", lambda *_a, **_k: _Stub())
    monkeypatch.setattr(registry, "client_for", lambda *_a, **_k: _Stub())
    spec_dir = str(_unstated_dir(tmp_path))
    async with make_client(routed_settings(test_api_key="mk", workspace=str(tmp_path))) as client:
        derived = await client.call_tool(
            "remote_derive",
            {"spec_dir": spec_dir, "namespace": "test-sheep", "name": "test_fgf5_dog_long_hair",
             "passes": ["gwas"]},
            raise_on_error=False,
        )
        checked = await client.call_tool(
            "registry_check",
            {"spec_dir": spec_dir, "namespace": "test-sheep", "name": "test_fgf5_dog_long_hair"},
            raise_on_error=False,
        )
        drafted = await client.call_tool(
            "remote_draft", {"spec_dir": spec_dir, "source": "clinvar"}, raise_on_error=False
        )
    for result in (derived, checked, drafted):
        _asks_for_the_line(str(result.content))


async def test_a_publish_refused_for_an_unstated_species_names_the_line(
    monkeypatch, make_client, tmp_path
):
    refusal = _unstated({})

    class _Refuses:
        def is_published(self, spec, *, namespace=None, name=None):
            return []

        def publish(self, *args, **kwargs):
            raise refusal

    monkeypatch.setattr(registry, "client_for", lambda *a, **kw: _Refuses())
    settings = Settings(offline=False, _env_file=None, test_api_key="mk", workspace=str(tmp_path))  # type: ignore[call-arg]
    spec = tmp_path / "hfe"
    shutil.copytree(REFERENCE_EXAMPLES / "hfe_hemochromatosis", spec)
    args = {"namespace": "test-sheep", "name": "hfe_hemochromatosis", "version": "1.0.0",
            "spec_dir": str(spec), "target": "test"}
    async with make_client(settings=settings) as client:
        result = (await client.call_tool("registry_publish", args)).data
    assert result.success is False and "refused the publish" in result.message
    _asks_for_the_line(result.message)


def test_validate_says_its_species_warning_is_what_blocks() -> None:
    """Registry 0.45's `/validate` answers `valid: true`, `would_publish_module_level: false`
    and the reason in `warnings` for an animal build with no species. `blocking` was empty."""
    warning = (
        "module_spec.yaml states no species, and its genome_build ROS_Cfam_1.0 is an assembly "
        "of NCBI taxon 9615. Add `species: 9615` to module_spec.yaml"
    )
    report = ValidationReport(
        valid=True, strict=True, would_publish_module_level=False, name_matches_path=True,
        warnings=[warning],
    )
    out = _preflight(
        report, spec_dir="/tmp/spec", namespace="test-sheep", name="fgf5",
        target="test", registry_url="https://module-polygon.just-dna.life",
    )
    assert out.module_level_clear is False and out.errors == []
    assert any("`species: 9615`" in line for line in out.blocking), out.blocking


def test_validate_never_calls_an_unmarked_warning_the_reason() -> None:
    """With no species warning, the first of `warnings` is quoted as the first, not the reason."""
    report = ValidationReport(
        valid=True, strict=True, would_publish_module_level=False, name_matches_path=True,
        warnings=["description is longer than fifteen words", "README.md names no source"],
    )
    out = _preflight(
        report, spec_dir="/tmp/spec", namespace="test-sheep", name="fgf5",
        target="test", registry_url="https://module-polygon.just-dna.life",
    )
    line = next(b for b in out.blocking if "reports no validation error" in b)
    assert "read `warnings` (2)" in line and "The first: description is longer" in line
    assert "its reason is" not in line
