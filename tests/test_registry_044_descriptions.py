"""Registry 0.44 and compiler 0.14 facts an agent reads only in a tool's description.

Each is a row of `docs/adoption/REGISTRY_0_44.md` whose skill already carried it while the
description an agent calling the tool reads did not. The haystack is checked before the needle, so
a renamed tool fails as a missing tool rather than passing as a missing clause.
"""

import pytest

_CLAUSES = {
    # RM695, known until 0.15: a mirrored indel pair at one position can both match one line.
    "enrich_gwas_summary_stats": ("`effect_allele`", "`other_allele`", "indel"),
    # RM703, known until 0.15: `pgx=true` can pass a genotype a deletion cannot produce.
    "registry_check": ("ClinPGx deletion annotation",),
    # §2: `missing_ref_count` on the detail's `verification.checks[]`; null is not reported.
    "registry_get_module": ("`missing_ref_count`", "never zero"),
    # §2: `passes=gwas` offline answers from the server's dated release, named in `dataset`.
    "remote_derive": ("dated release", "`dataset`", "`skipped`"),
}


@pytest.mark.parametrize("tool", sorted(_CLAUSES))
async def test_the_description_carries_the_note(client, tool: str) -> None:
    tools = {t.name: t for t in await client.list_tools()}
    assert tool in tools, sorted(tools)
    description = tools[tool].description or ""
    assert len(description) > 200, description
    for clause in _CLAUSES[tool]:
        assert clause in description, (tool, clause)
