"""Carry a ClinVar draft's `panel_provenance:` block into `module_spec.yaml` (0.10, RM265).

Upstream's drafter merges the panel blocks it read with this run's genes, significance and
snapshot pin, and hands the merged block back as `ClinVarDraftResult.panel_provenance`; its
CLI prints it for the author to paste. Here the tool writes it, because an agent driving
the server has no terminal to paste from, and a drafted panel without the block cannot tell
a gene with no row from one nobody asked for. `genes_unmatched` is upstream's "requested
genes with no row in variants.csv" (`clinvar_draft._record_unmatched`): a row of any origin
takes a gene off it, a hand-authored one included, so it says nothing about what ClinVar
holds for a gene that has rows (F196).

The write is narrow on purpose. Only the top-level `panel_provenance:` key changes: every
other byte of the file stays, comments and placeholders included, since `manifest.inputs[]`
hashes it raw. The deprecated `panel:` block is left for its own warning to retire. Three
outcomes, never two:

- **written**: the block went in, read back equal through upstream's own reader, and the
  move is in `logs/authoring.log`;
- **unchanged**: the file already says exactly this;
- **withheld**: nothing was written, with the reason. An authored `significance` that
  differs from this run's predicate is withheld rather than overwritten: rows drafted under
  two predicates leave a choice about what the block claims, and that choice is the
  author's. A block that does not read back equal is withheld too, the original bytes put
  back first.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml
from just_dna_enricher.enrich.build_declaration import read_draft_spec
from just_dna_format.manifest import PanelProvenance

from just_module_creator.overrides import utc_now
from just_module_creator.tools.provenance import append_move

MODULE_SPEC = "module_spec.yaml"
_KEY = "panel_provenance"
_BLOCK_START = re.compile(rf"^{_KEY}:", re.MULTILINE)
_TOP_LEVEL = re.compile(r"^\S", re.MULTILINE)


@dataclass(frozen=True)
class PanelWrite:
    """What happened to the block: `written`, `unchanged` or `withheld`, and why."""

    status: str
    why: str | None = None


def _authored(spec_dir: Path) -> PanelProvenance | None:
    config = read_draft_spec(spec_dir, reading=("panel", _KEY))
    return config.panel_provenance if config is not None else None


def render(panel: PanelProvenance, newline: str = "\n") -> str:
    """The block as upstream's CLI prints it, one top-level key."""
    text = yaml.safe_dump({_KEY: panel.model_dump(mode="json")}, sort_keys=False)
    return text.replace("\n", newline)


def _replace_block(text: str, block: str, newline: str) -> str:
    match = _BLOCK_START.search(text)
    if match is None:
        if text and not text.endswith(("\n", "\r")):
            text += newline
        return text + block
    following = _TOP_LEVEL.search(text, match.end())
    end = following.start() if following is not None else len(text)
    return text[: match.start()] + block + text[end:]


def carry(spec_dir: Path, panel: PanelProvenance, *, by: str) -> PanelWrite:
    """Write `panel` as the spec's `panel_provenance:` block, verified and logged."""
    spec = spec_dir / MODULE_SPEC
    if not spec.is_file():
        return PanelWrite("withheld", f"there is no {MODULE_SPEC} to carry it into")
    authored = _authored(spec_dir)
    if authored is not None:
        if authored.model_dump(mode="json") == panel.model_dump(mode="json"):
            return PanelWrite("unchanged")
        if "significance" in authored.model_fields_set and set(authored.significance) != set(
            panel.significance
        ):
            return PanelWrite(
                "withheld",
                f"the authored significance {sorted(authored.significance)} differs from this "
                f"run's {sorted(panel.significance)}: which predicate the block states is yours "
                f"to decide, so the block was not written",
            )
    original = spec.read_bytes()
    text = original.decode("utf-8")
    newline = "\r\n" if "\r\n" in text else "\n"
    spec.write_bytes(_replace_block(text, render(panel, newline), newline).encode("utf-8"))
    back = _authored(spec_dir)
    if back is None or back.model_dump(mode="json") != panel.model_dump(mode="json"):
        spec.write_bytes(original)
        return PanelWrite(
            "withheld", "the written block did not read back equal, so the file was restored"
        )
    append_move(
        spec_dir,
        f"{utc_now()} spec {MODULE_SPEC} {_KEY} written by {by}: genes={panel.genes} "
        f"significance={panel.significance} reference_sha256={panel.reference_sha256} "
        f"genes_unmatched={panel.genes_unmatched}",
    )
    return PanelWrite("written")
