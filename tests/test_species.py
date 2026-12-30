"""A new module states its species and its genome build (RM185, compiler 0.14)."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml
from fastmcp.exceptions import ToolError
from just_dna_enricher.pass_species import (
    SpeciesDeclarationError,
    SpeciesDecline,
    SpeciesMismatch,
)
from just_dna_format.spec import ModuleSpecConfig
from just_dna_format.spelling import ASSEMBLIES

from just_module_creator import species

# The preview page's own example (PREVIEW_0_14.md, 99eb40de): FGF5 C95F, long hair in dogs.
DOG = 9615
DOG_BUILD = "ROS_Cfam_1.0"


def test_the_format_knows_the_builds_this_file_names() -> None:
    # Anchor: if the format's table moved, the cases below test nothing.
    assert ASSEMBLIES[DOG_BUILD].taxon == DOG
    assert ASSEMBLIES["GRCh38"].taxon == species.HUMAN
    assert DOG_BUILD in species.builds_for(DOG)


def test_nothing_stated_is_human_on_grch38() -> None:
    assert species.resolve(None, None) == species.SpeciesChoice(9606, "GRCh38", defaulted=True)


def test_a_build_alone_gives_its_species() -> None:
    assert species.resolve(None, DOG_BUILD).species == DOG


def test_a_non_human_species_without_a_build_is_refused_naming_its_builds() -> None:
    with pytest.raises(species.SpeciesError, match=DOG_BUILD):
        species.resolve(DOG, None)


def test_a_build_of_another_species_is_refused() -> None:
    with pytest.raises(species.SpeciesError, match="taxon 9606, not 9615"):
        species.resolve(DOG, "GRCh38")


def test_a_build_spelled_another_way_is_refused() -> None:
    # PREVIEW_0_14 § 2.7: builds are accepted only in the format's exact spelling.
    with pytest.raises(species.SpeciesError, match="spell it exactly"):
        species.resolve(None, "canfam3.1")


def test_stamp_replaces_the_template_keys_and_appends_missing_ones() -> None:
    choice = species.SpeciesChoice(DOG, DOG_BUILD, defaulted=False)
    replaced = yaml.safe_load(species.stamp("a: 1\ngenome_build: GRCh38\nspecies: 9606\n", choice))
    appended = yaml.safe_load(species.stamp("a: 1\n", choice))
    assert replaced == appended == {"a": 1, "genome_build": DOG_BUILD, "species": DOG}


async def test_scaffold_writes_a_dog_spec_the_format_reads_as_a_dog(client, tmp_path) -> None:
    target = tmp_path / "spec"
    result = await client.call_tool(
        "scaffold_module",
        {"spec_dir": str(target), "name": "fgf5_hair", "genome_build": DOG_BUILD},
    )
    assert (result.data.species_taxon, result.data.genome_build) == (DOG, DOG_BUILD)
    doc = yaml.safe_load((target / "module_spec.yaml").read_text(encoding="utf-8"))
    assert (doc["species"], doc["genome_build"]) == (DOG, DOG_BUILD)
    # The format's own model reads the stamped keys back, not only our YAML reader; the
    # three placeholders are the author's to fill, so the test fills them first.
    doc["module"].update(
        title="FGF5 long hair", description="Long hair in dogs", report_title="Coat length"
    )
    config = ModuleSpecConfig.model_validate(doc)
    assert (config.species, config.genome_build) == (DOG, DOG_BUILD)


async def test_scaffold_states_human_when_nothing_is_said(client, tmp_path) -> None:
    target = tmp_path / "spec"
    await client.call_tool("scaffold_module", {"spec_dir": str(target), "name": "m"})
    doc = yaml.safe_load((target / "module_spec.yaml").read_text(encoding="utf-8"))
    assert (doc["species"], doc["genome_build"]) == (9606, "GRCh38")


async def test_scaffold_refuses_a_dog_without_a_build_and_writes_nothing(client, tmp_path) -> None:
    target = tmp_path / "spec"
    with pytest.raises(ToolError, match=DOG_BUILD):
        await client.call_tool(
            "scaffold_module", {"spec_dir": str(target), "name": "m", "species_taxon": DOG}
        )
    assert not (target / "module_spec.yaml").exists()


async def test_scaffold_leaves_an_existing_spec_as_the_author_wrote_it(client, tmp_path) -> None:
    target = tmp_path / "spec"
    await client.call_tool("scaffold_module", {"spec_dir": str(target), "name": "m"})
    before = (target / "module_spec.yaml").read_bytes()
    await client.call_tool(
        "scaffold_module",
        {
            "spec_dir": str(target),
            "name": "m",
            "kinds": ["variants.csv"],
            "genome_build": DOG_BUILD,
        },
    )
    assert (target / "module_spec.yaml").read_bytes() == before


async def _dog(client, tmp_path) -> str:
    target = tmp_path / "dog"
    await client.call_tool(
        "scaffold_module",
        {
            "spec_dir": str(target),
            "name": "dog_fgf5",
            "kinds": ["variants.csv", "studies.csv"],
            "species_taxon": DOG,
            "genome_build": DOG_BUILD,
        },
    )
    return str(target)


@pytest.mark.parametrize("tool", ["enrich_gwas_effects", "enrich_facts", "check_variant_impact"])
async def test_a_human_only_pass_says_a_dog_module_skips_it(client, tmp_path, tool) -> None:
    """Enricher RM667 refuses a human-only source for a dog module. Unhandled, it reached the
    agent as "Error calling tool: ...". `client` runs the first two as background tasks,
    outside any middleware, so this is the path that has to hold."""
    spec_dir = await _dog(client, tmp_path)
    result = await client.call_tool(tool, {"spec_dir": spec_dir}, raise_on_error=False)
    assert result.is_error
    text = result.content[0].text  # type: ignore[union-attr]
    assert text.startswith(f"{tool} did nothing and wrote nothing"), text
    assert f"species {DOG}" in text
    assert "Error calling tool" not in text


async def test_the_decline_holds_on_the_handshake_wire_too(make_client, tmp_path) -> None:
    async with make_client() as legacy:
        spec_dir = await _dog(legacy, tmp_path)
        result = await legacy.call_tool(
            "enrich_gwas_effects", {"spec_dir": spec_dir}, raise_on_error=False
        )
    assert result.content[0].text.startswith("enrich_gwas_effects did nothing")  # type: ignore[union-attr]


def test_a_species_refusal_is_found_inside_a_group_and_a_cause() -> None:
    mismatch = SpeciesMismatch(
        "x", declined=SpeciesDecline(pass_name="enrich_gwas", source="GWAS Catalog", species=DOG)
    )
    try:
        try:
            raise ExceptionGroup("run", [mismatch])
        except ExceptionGroup as group:
            raise RuntimeError("wrapped") from group
    except RuntimeError as outer:
        assert species._species_refusal(outer) is mismatch
    assert species._species_refusal(RuntimeError("other")) is None


def test_a_contradictory_species_declaration_is_found_and_is_not_a_decline() -> None:
    """Enricher 0.16 (RM742): a spec whose species and build name two taxa stops every pass.

    The same walk finds it, and the sentence must not tell the author to skip the step: nothing
    of this module can be enriched until the two cells agree. Neither class descends from the
    other, so finding one must not depend on the order they are tested in.
    """
    error = SpeciesDeclarationError(
        "module_spec.yaml: species 9606 disagrees with genome_build 'CanFam3.1' (NCBI taxon 9615)."
    )
    try:
        try:
            raise ExceptionGroup("run", [error])
        except ExceptionGroup as group:
            raise RuntimeError("wrapped") from group
    except RuntimeError as outer:
        found = species._species_refusal(outer)
    assert found is error
    said = species._refusal_message("enrich_module", error)
    assert said.startswith("enrich_module did nothing and wrote nothing")
    assert "disagrees with genome_build" in said, "upstream's own sentence is passed through"
    assert "skip" not in said.lower(), "a contradiction is corrected, never skipped"
    assert "Every pass is stopped by this" in said


@pytest.mark.parametrize("tool", ["enrich_gwas_effects", "enrich_facts"])
async def test_an_animal_build_with_no_species_is_asked_for_the_line_not_told_to_skip(
    client, tmp_path, tool
) -> None:
    """Enricher 0.15 (RM706, RM728) refuses a known animal build that states no `species` with
    cause `species_unstated` and no `declined`. Our message once said "Skip this step", which
    leaves a dog module without its declaration; it now names the line and says to rerun."""
    spec_dir = Path(await _dog(client, tmp_path))
    spec = spec_dir / "module_spec.yaml"
    text = spec.read_text(encoding="utf-8")
    assert f"species: {DOG}" in text
    spec.write_text(text.replace(f"species: {DOG}\n", ""), encoding="utf-8")
    assert "species:" not in spec.read_text(encoding="utf-8")
    result = await client.call_tool(tool, {"spec_dir": str(spec_dir)}, raise_on_error=False)
    assert result.is_error
    message = result.content[0].text  # type: ignore[union-attr]
    assert message.startswith(f"{tool} did nothing and wrote nothing"), message
    assert f"species: {DOG}" in message
    assert "run the step again" in message
    assert "Skip this step" not in message
