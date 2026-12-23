"""`draft_from_clinvar` carries upstream's merged `panel_provenance:` block into the spec (0.10).

The block is upstream's (`ClinVarDraftResult.panel_provenance`, RM265); what is ours is the
write: one top-level key changed, every other byte kept, read back through upstream's own
reader, logged, and withheld where an authored value would be overwritten.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from conftest import offline_settings
from just_dna_enricher.clinvar_draft import ClinVarDraftResult
from just_dna_enricher.enrich.build_declaration import read_draft_spec
from just_dna_format.manifest import PanelProvenance

from just_module_creator import panelspec
from just_module_creator.tools import passes as passes_module

# The fixture's variants name MCM6 only, so LCT asked for and unmatched is the honest block.
PANEL = PanelProvenance(
    genes=["MCM6", "LCT"],
    genes_unmatched=["LCT"],
    significance=["likely_pathogenic", "pathogenic"],
)


def _read_back(spec_dir: Path) -> PanelProvenance | None:
    config = read_draft_spec(spec_dir, reading=("panel", "panel_provenance"))
    return config.panel_provenance if config is not None else None


def test_the_block_is_written_read_back_and_logged(spec_dir: Path) -> None:
    spec = spec_dir / "module_spec.yaml"
    before = spec.read_bytes()

    outcome = panelspec.carry(spec_dir, PANEL, by="draft_from_clinvar")

    assert outcome.status == "written"
    after = spec.read_bytes()
    assert after.startswith(before), "every byte before the block is kept"
    back = _read_back(spec_dir)
    assert back is not None and back.model_dump() == PANEL.model_dump()
    log = (spec_dir / "logs" / "authoring.log").read_text(encoding="utf-8")
    assert "panel_provenance written by draft_from_clinvar" in log
    assert str(spec_dir) not in log, "the log publishes, so no absolute path goes in it"


def test_a_second_identical_run_changes_nothing(spec_dir: Path) -> None:
    assert panelspec.carry(spec_dir, PANEL, by="draft_from_clinvar").status == "written"
    spec = spec_dir / "module_spec.yaml"
    once = spec.read_bytes()
    log_once = (spec_dir / "logs" / "authoring.log").read_bytes()

    assert panelspec.carry(spec_dir, PANEL, by="draft_from_clinvar").status == "unchanged"
    assert spec.read_bytes() == once
    assert (spec_dir / "logs" / "authoring.log").read_bytes() == log_once


def test_only_the_block_moves_when_one_is_already_there(spec_dir: Path) -> None:
    spec = spec_dir / "module_spec.yaml"
    text = spec.read_text(encoding="utf-8")
    last = "genome_build: GRCh38\n"
    assert text.endswith(last), "the fixture's last key moved; this test splits on it"
    head = text[: -len(last)]
    old = PanelProvenance(genes=["MCM6"], significance=["likely_pathogenic", "pathogenic"])
    tail = "# a comment the author wrote after the block\n" + last
    spec.write_text(head + panelspec.render(old) + tail, encoding="utf-8")

    assert panelspec.carry(spec_dir, PANEL, by="draft_from_clinvar").status == "written"
    text = spec.read_text(encoding="utf-8")
    assert text.startswith(head)
    assert text.endswith(tail), "a top-level comment and key after the block survive"
    assert text.count("panel_provenance:") == 1


def test_an_authored_significance_that_differs_is_withheld_not_overwritten(
    spec_dir: Path,
) -> None:
    spec = spec_dir / "module_spec.yaml"
    authored = PanelProvenance(genes=["MCM6"], significance=["uncertain_significance"])
    spec.write_text(spec.read_text(encoding="utf-8") + panelspec.render(authored), encoding="utf-8")
    before = spec.read_bytes()

    outcome = panelspec.carry(spec_dir, PANEL, by="draft_from_clinvar")

    assert outcome.status == "withheld"
    assert outcome.why is not None and "uncertain_significance" in outcome.why
    assert spec.read_bytes() == before
    assert not (spec_dir / "logs" / "authoring.log").exists()


def test_crlf_files_keep_their_newlines(spec_dir: Path) -> None:
    spec = spec_dir / "module_spec.yaml"
    spec.write_bytes(spec.read_bytes().replace(b"\n", b"\r\n"))

    assert panelspec.carry(spec_dir, PANEL, by="draft_from_clinvar").status == "written"
    raw = spec.read_bytes()
    assert raw.count(b"\n") == raw.count(b"\r\n")


async def test_the_written_block_validates_where_a_doctored_one_warns(
    make_client, spec_dir: Path
) -> None:
    """Could this have failed: a block naming MCM6 unmatched, though rows name it, warns.

    Since RM517 (0.12) only rows under the block's `significance` count as naming a gene, and
    the fixture's rows carry no `clin_sig`, so the doctored block drops the filter: an empty
    one admits every row."""
    spec = spec_dir / "module_spec.yaml"
    head = spec.read_text(encoding="utf-8")

    async def warnings_for(block: PanelProvenance) -> list[str]:
        spec.write_text(head + panelspec.render(block), encoding="utf-8")
        async with make_client(offline_settings()) as client:
            result = await client.call_tool("validate_module", {"spec_dir": str(spec_dir)})
        return [w for w in result.data.warnings if "panel_provenance" in w]

    doctored = PANEL.model_copy(update={"genes_unmatched": ["MCM6"], "significance": []})
    assert await warnings_for(PANEL.model_copy(update={"genes_unmatched": ["MCM6"]})) == [], (
        "a row with no clin_sig is unknown under a filter, never a match (RM517)"
    )
    assert any("already appear in variants.csv" in m for m in await warnings_for(doctored))
    assert await warnings_for(PANEL) == []


async def test_the_tool_writes_the_block_and_previews_it_on_a_dry_run(
    make_client, spec_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Upstream's drafter is replaced by its answer; the write is the tool's own."""
    monkeypatch.setattr(
        passes_module,
        "draft_gene_panel",
        lambda *a, **k: ClinVarDraftResult(panel_provenance=PANEL.model_copy()),
    )
    spec = spec_dir / "module_spec.yaml"
    before = spec.read_bytes()
    async with make_client(offline_settings()) as client:
        preview = await client.call_tool(
            "draft_from_clinvar",
            {
                "spec_dir": str(spec_dir),
                "genes": ["MCM6", "LCT"],
                "use": "unstated",
                "dry_run": True,
            },
        )
        assert preview.data.panel_provenance_status == "preview"
        assert spec.read_bytes() == before

        applied = await client.call_tool(
            "draft_from_clinvar",
            {"spec_dir": str(spec_dir), "genes": ["MCM6", "LCT"], "use": "unstated"},
        )
    assert applied.data.panel_provenance_status == "written"
    assert applied.data.panel_provenance["genes_unmatched"] == ["LCT"]
    back = _read_back(spec_dir)
    assert back is not None and back.genes == ["MCM6", "LCT"]
