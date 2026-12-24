"""Which species and genome build a new module states (RM185, compiler 0.14).

A module compiled by 0.14 that leaves `species` or `genome_build` out compiles with a warning
that a 0.13 reader refuses, so every module we create states both: `9606` and its build for a
human one. The builds and their taxa come from `just_dna_format.spelling.ASSEMBLIES`, never a
list of ours; a build is accepted only in that exact spelling.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from just_dna_format.spelling import ASSEMBLIES

HUMAN = 9606
#: The build a human module defaults to: the one the format's own spec template writes.
HUMAN_DEFAULT_BUILD = "GRCh38"


class SpeciesError(ValueError):
    """A species and build that cannot be stated together, with the reason in words."""


@dataclass(frozen=True)
class SpeciesChoice:
    species: int
    genome_build: str
    defaulted: bool


def builds_for(taxon: int) -> list[str]:
    """The builds the format knows for `taxon`, sorted."""
    return sorted(name for name, assembly in ASSEMBLIES.items() if assembly.taxon == taxon)


def resolve(species: int | None, genome_build: str | None) -> SpeciesChoice:
    """Fill in the half not given, and refuse a pair the format would not accept.

    Neither given: human on `GRCh38`. A build alone gives its species. A non-human species
    alone is refused, because upstream would default its build to human `GRCh38`.
    """
    if genome_build is not None and genome_build not in ASSEMBLIES:
        raise SpeciesError(
            f"{genome_build!r} is not a build the format knows; spell it exactly as one of: "
            f"{', '.join(sorted(ASSEMBLIES))}"
        )
    if species is not None and species <= 0:
        raise SpeciesError(f"species must be an NCBI taxon id above zero, not {species}")
    if species is None and genome_build is None:
        return SpeciesChoice(HUMAN, HUMAN_DEFAULT_BUILD, defaulted=True)
    if species is None:
        assert genome_build is not None
        return SpeciesChoice(ASSEMBLIES[genome_build].taxon, genome_build, defaulted=False)
    if genome_build is None:
        if species == HUMAN:
            return SpeciesChoice(HUMAN, HUMAN_DEFAULT_BUILD, defaulted=False)
        known = builds_for(species)
        raise SpeciesError(
            f"species {species} needs a genome_build: without one the build would default to "
            f"the human {HUMAN_DEFAULT_BUILD}. "
            + (
                f"Builds known for it: {', '.join(known)}."
                if known
                else "The format knows no build for this taxon, so its rows' chromosomes "
                "cannot be checked; ask the format to add one."
            )
        )
    taxon = ASSEMBLIES[genome_build].taxon
    if taxon != species:
        raise SpeciesError(
            f"{genome_build} is a build of taxon {taxon}, not {species}. "
            f"Builds known for {species}: {', '.join(builds_for(species)) or 'none'}."
        )
    return SpeciesChoice(species, genome_build, defaulted=False)


_TOP_KEY = re.compile(r"^(species|genome_build):.*$", re.MULTILINE)


def stamp(spec_text: str, choice: SpeciesChoice) -> str:
    """`module_spec.yaml`'s text with its top-level `species` and `genome_build` set.

    Text, not a YAML round trip, so the template's order and comments stay as written.
    """
    values = {"species": str(choice.species), "genome_build": choice.genome_build}
    seen: set[str] = set()

    def put(match: re.Match[str]) -> str:
        key = match.group(1)
        seen.add(key)
        return f"{key}: {values[key]}"

    text = _TOP_KEY.sub(put, spec_text)
    missing = [k for k in ("genome_build", "species") if k not in seen]
    if missing:
        if not text.endswith("\n"):
            text += "\n"
        text += "".join(f"{k}: {values[k]}\n" for k in missing)
    return text
