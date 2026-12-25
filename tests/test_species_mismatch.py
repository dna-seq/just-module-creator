"""Registry 0.44's `422 species_mismatch`: a human-only pass asked of a module about a dog.

The refusal comes before anything runs and refunds the token. It is neither a spec that did not
validate (F326's gloss on `remote_derive`) nor an argument typo, so each route says which passes
to drop. The bodies are built by the producer itself: the registry's own species gate over the
module's `module_spec.yaml`, mapped to its 422 by the router's own `_publish_http_error`, then
raised as the `RegistryError` its client raises on a 422.
"""

from __future__ import annotations

from collections.abc import Mapping
from pathlib import Path

import pytest
from conftest import routed_settings
from fastmcp.exceptions import ToolError
from just_dna_registry import RegistryError
from just_dna_registry.api.routers.publish import _publish_http_error
from just_dna_registry.services import species_gate
from just_dna_registry.services.publish import PublishError

from just_module_creator.settings import Settings
from just_module_creator.tools import proxy, registry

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
