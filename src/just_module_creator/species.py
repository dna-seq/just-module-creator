"""Which species and genome build a new module states (RM185, compiler 0.14).

A module compiled by 0.14 that leaves `species` or `genome_build` out compiles with a warning
that a 0.13 reader refuses, so every module we create states both: `9606` and its build for a
human one. The builds and their taxa come from `just_dna_format.spelling.ASSEMBLIES`, never a
list of ours; a build is accepted only in that exact spelling.
"""

from __future__ import annotations

import functools
import inspect
import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from just_dna_enricher.pass_species import SpeciesDeclarationError, SpeciesMismatch
from just_dna_format.spelling import ASSEMBLIES, module_taxon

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
        # `module_taxon(None, build)` is how upstream's own species gate reads a build's taxon
        # (enricher 0.16, RM742), so our refusal and its refusal cannot drift apart.
        build_taxon = module_taxon(None, genome_build)
        assert build_taxon is not None  # genome_build is in ASSEMBLIES, checked above
        return SpeciesChoice(build_taxon, genome_build, defaulted=False)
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
    taxon = module_taxon(None, genome_build)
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


def _species_refusal(
    exc: BaseException | None,
) -> SpeciesMismatch | SpeciesDeclarationError | None:
    """The species refusal behind an exception: itself, its causes, or inside a group.

    Two unrelated types, searched in one walk because a caller handles them in one place.
    `SpeciesMismatch` is a coverage decline (the module is fine, this source cannot serve it);
    `SpeciesDeclarationError` (enricher 0.16, RM742) is the spec contradicting itself, which stops
    even a run that would survive a decline. Neither is a subclass of the other, so the order of
    the `isinstance` test below carries no risk of one shadowing the other.
    """
    pending: list[BaseException] = [exc] if exc is not None else []
    seen: set[int] = set()
    while pending:
        current = pending.pop()
        if id(current) in seen:
            continue
        seen.add(id(current))
        if isinstance(current, (SpeciesMismatch, SpeciesDeclarationError)):
            return current
        if isinstance(current, BaseExceptionGroup):
            pending.extend(current.exceptions)
        for linked in (current.__cause__, current.__context__):
            if linked is not None:
                pending.append(linked)
    return None


def declined_message(tool: str, mismatch: SpeciesMismatch) -> str:
    """What a pass that cannot serve the module's species tells the agent, in place of an error."""
    # Enricher 0.15 (RM706, RM728): a known animal build with no `species` line is refused with
    # cause `species_unstated` and no `declined`. Skipping the step is the wrong advice there: the
    # module is missing a declaration, and upstream's message names the line to add. `advice`
    # (R2-2) lists the sidecars a human run left behind; upstream asks it shown only on a refusal.
    advice = f" {mismatch.advice.strip()}" if mismatch.advice.strip() else ""
    if mismatch.cause == "species_unstated":
        return (
            f"{tool} did nothing and wrote nothing: this module's `genome_build` is another "
            f"species' assembly and `module_spec.yaml` states no `species`. {mismatch} Add that "
            "line to `module_spec.yaml` (it is the author's declaration, logged through "
            f"`record_override`), then run the step again.{advice}"
        )
    declined = mismatch.declined
    if declined is None:
        return f"{tool} did nothing: {mismatch} Skip this step for this module.{advice}"
    return (
        f"{tool} did nothing and wrote nothing: it reads {declined.source}, which covers no "
        f"module for species {declined.species}. Skip this step for this module; it is not a "
        f"fault in the module, and nothing about it was checked.{advice}"
    )


def _refusal_message(tool: str, refusal: SpeciesMismatch | SpeciesDeclarationError) -> str:
    """The sentence for whichever of the two refusals was raised."""
    if isinstance(refusal, SpeciesDeclarationError):
        return contradiction_message(tool, refusal)
    return declined_message(tool, refusal)


def contradiction_message(tool: str, error: SpeciesDeclarationError) -> str:
    """What an unreadable or self-contradicting species declaration tells the agent.

    Not a decline: nothing about this module can be enriched until the spec is corrected, so the
    advice is never "skip this step". Upstream's own sentence names the two cells and the taxon it
    read from the build (enricher 0.16, RM742); it is passed through rather than restated.
    """
    return (
        f"{tool} did nothing and wrote nothing: this module's species declaration cannot be read "
        f"as it stands. {error} Correct `species` or `genome_build` in `module_spec.yaml` so the "
        "two name one taxon (the author's declaration, logged through `record_override`), then "
        "run the step again. Every pass is stopped by this, not just this one."
    )


def declines(fn: Callable[..., Any]) -> Callable[..., Any]:
    """`fn`, with a pass's species refusal (enricher RM667) said as one plain sentence.

    Upstream raises `SpeciesMismatch` from every pass whose sources cover only humans when the
    module states another species. Unhandled, it reached the agent as "Error calling tool: ...",
    which reads as a defect to repair. The call still fails, honestly: nothing ran. Wrapping the
    function (not a middleware) is what reaches a background task, which runs outside the
    middleware chain.
    """
    if inspect.iscoroutinefunction(fn):

        @functools.wraps(fn)
        async def wrapped_async(*args: Any, **kwargs: Any) -> Any:
            try:
                return await fn(*args, **kwargs)
            except Exception as exc:
                refusal = _species_refusal(exc)
                if refusal is None:
                    raise
                raise ToolError(_refusal_message(fn.__name__, refusal)) from exc

        return wrapped_async

    @functools.wraps(fn)
    def wrapped(*args: Any, **kwargs: Any) -> Any:
        try:
            return fn(*args, **kwargs)
        except Exception as exc:
            refusal = _species_refusal(exc)
            if refusal is None:
                raise
            raise ToolError(_refusal_message(fn.__name__, refusal)) from exc

    return wrapped


def wrap_tool_registration(server: FastMCP) -> None:
    """Make every tool `server.tool` registers from here on decline a species it cannot serve.

    Shadows the instance's `tool` decorator (public API only, both of its call shapes), so a
    tool added later cannot forget the wrapper. Call it before any `register_*`.
    """
    original = server.tool

    def tool(name_or_fn: Any = None, **kwargs: Any) -> Any:
        if callable(name_or_fn):
            return original(declines(name_or_fn), **kwargs)
        decorator = original(name_or_fn, **kwargs)
        return lambda fn: decorator(declines(fn))

    server.tool = tool
