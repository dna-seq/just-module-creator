"""The upstream pins say what the contract is, and no more (D6).

The person, 2026-12-23: "Contract compatibility is between minor versions, should be =~ current
minor." A registry refuses a client on another `just-dna-format` 0.x minor, so format, compiler
and enricher are pinned to exactly one minor, any patch. The registry client's own minor is not
the contract: it floors its format itself, so a ceiling on it only refused fixes.
"""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONTRACT = ("just-dna-compiler", "just-dna-format", "just-dna-enricher")


def _pins() -> dict[str, str]:
    declared = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["dependencies"]
    pins = {}
    for spec in declared:
        found = re.match(r"([A-Za-z0-9_.-]+)(\[[^\]]*\])?\s*(.*)", spec)
        assert found is not None, spec
        pins[found.group(1)] = found.group(3)
    return pins


def test_the_contract_libraries_are_pinned_to_one_minor_any_patch() -> None:
    pins = _pins()
    assert set(CONTRACT) <= set(pins), "a contract library is no longer declared"
    minors = set()
    for name in CONTRACT:
        spec = pins[name]
        found = re.fullmatch(r">=0\.(\d+)\.(\d+),<0\.(\d+)", spec)
        assert found is not None, f"{name} is pinned {spec!r}, not one 0.x minor"
        floor, ceiling = int(found.group(1)), int(found.group(3))
        assert ceiling == floor + 1, f"{name} {spec!r} spans other than one minor"
        minors.add(floor)
    assert len(minors) == 1, f"the three contract libraries sit on different minors: {minors}"


def test_the_registry_client_floors_and_never_caps() -> None:
    spec = _pins()["just-dna-registry"]
    assert spec.startswith(">="), spec
    assert "<" not in spec, f"just-dna-registry is capped ({spec!r}); its minor is not the contract"
