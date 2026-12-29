"""`scripts/move_finding.py` moves one finding and refuses to carry another (desk #809).

The slip it exists for: a helper that cut at the next `---` swept eleven open findings into
`previous_issues.md` with F225, because F225 had no separator (9a5ce09, put back in 36c75bb).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "scripts" / "move_finding.py"

OPEN = """# Dogfooding — open findings

Intro text.

## F225 — `registry_yank` promises a previous version

**Found:** 2026-12-12 · **Severity:** low · **Status:** open, ours · Asset `assets/x`.

Body of F225, with no separator after it.

## F224 — another open one

**Severity:** medium · **Status:** open, upstream's.

---

## The 2026-08-31 round: a section that is not a finding

Text.

## F34 — the last one

**Status:** open, ours
"""

RESOLVED = """# Previously resolved findings

Intro.

## F200 — an old one

**Status:** fixed in 0.48.31
"""


def _run(tmp_path: Path, open_text: str, *args: str) -> tuple[int, str, str, str]:
    o, r = tmp_path / "dogfooding.md", tmp_path / "previous_issues.md"
    o.write_text(open_text, encoding="utf-8")
    r.write_text(RESOLVED, encoding="utf-8")
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *args, "--open-file", str(o), "--resolved-file", str(r)],
        capture_output=True,
        text=True,
        check=False,
    )
    after = o.read_text(encoding="utf-8"), r.read_text(encoding="utf-8")
    return done.returncode, done.stderr, *after


def test_a_finding_with_no_separator_moves_alone(tmp_path: Path) -> None:
    code, err, new_open, new_resolved = _run(tmp_path, OPEN, "F225", "fixed in 0.48.32 ·")
    assert code == 0, err
    assert "## F225" not in new_open
    assert "## F224" in new_open and "## F34" in new_open and "a section that is not" in new_open
    assert new_resolved.index("## F225") < new_resolved.index("## F200"), "newest first"
    assert "**Status:** fixed in 0.48.32 · Asset `assets/x`." in new_resolved
    assert "F224" not in new_resolved


def test_the_last_finding_moves_and_the_section_before_it_stays(tmp_path: Path) -> None:
    code, err, new_open, new_resolved = _run(tmp_path, OPEN, "F34", "fixed in 0.48.40")
    assert code == 0, err
    assert new_open.rstrip().endswith("Text.")
    assert "**Status:** fixed in 0.48.40\n" in new_resolved


def test_a_block_carrying_another_finding_is_refused_and_nothing_written(tmp_path: Path) -> None:
    nested = OPEN.replace("Body of F225,", "### F223 — a finding nested under it\n\nBody of F225,")
    code, err, new_open, new_resolved = _run(tmp_path, nested, "F225", "fixed ·")
    assert code == 1
    assert "also carries F223" in err
    assert new_open == nested and new_resolved == RESOLVED


def test_refusals_without_a_status_or_already_resolved(tmp_path: Path) -> None:
    bare = OPEN.replace(" · **Status:** open, upstream's.", "")
    code, err, new_open, _ = _run(tmp_path, bare, "F224", "fixed")
    assert code == 1 and "no `**Status:**`" in err and new_open == bare

    twice = OPEN.replace("## F34 —", "## F200 —")
    code, err, _, new_resolved = _run(tmp_path, twice, "F200", "fixed")
    assert code == 1 and "already in the resolved" in err and new_resolved == RESOLVED

    code, err, _, _ = _run(tmp_path, OPEN, "F999", "fixed")
    assert code == 1 and "no `## F999 —` heading" in err


def test_a_bold_open_status_is_replaced_to_its_closing_marks(tmp_path: Path) -> None:
    # F191's line (119c7531^): the open claim bolded across a line break, the paragraph going on.
    bold = OPEN.replace(
        "**Status:** open, upstream's.",
        "**Status:** **open, narrowed on 0.48.52: gone where this\nmachine holds the lane."
        " Not to move.** Upstream's (enricher),\nfiled as format S186.",
    )
    status = "resolved: fixed here in 0.48.54."
    code, err, new_open, new_resolved = _run(tmp_path, bold, "F224", status)
    assert code == 0, err
    assert "## F224" not in new_open
    kept = f"**Status:** {status} Upstream's (enricher),\nfiled as format S186."
    assert kept in new_resolved
    assert "Not to move" not in new_resolved and "**open" not in new_resolved


def test_a_status_wrapped_over_lines_is_replaced_whole(tmp_path: Path) -> None:
    # F343's line (dac2bc44^): the field before it ends the line above, and the status runs over
    # three lines up to its asset. The old form took the first line and left the other two.
    wrapped = OPEN.replace(
        "**Severity:** medium · **Status:** open, upstream's.",
        "**Severity:** high ·\n**Status:** open; ours (the docstring). The registry\n"
        "documents the hazard; whether it should warn too is\n"
        "upstream's, for the liaison. Asset `assets/rename_dry_runs_polygon`.",
    )
    code, err, _, new_resolved = _run(tmp_path, wrapped, "F224", "fixed in 0.48.71 ·")
    assert code == 0, err
    kept = "**Status:** fixed in 0.48.71 · Asset `assets/rename_dry_runs_polygon`."
    assert f"**Severity:** high ·\n{kept}" in new_resolved
    assert "documents the hazard" not in new_resolved and "for the liaison" not in new_resolved


def test_a_status_that_does_not_open_with_open_moves_and_is_printed(tmp_path: Path) -> None:
    # F277's (b4117795^) and F34's: half done here, or upstream's, and neither begins "open".
    # A field after the status stays.
    half = OPEN.replace(
        "**Status:** open, upstream's.",
        "**Status:** our half done 2026-12-16, open upstream · **Owner:** the liaison",
    )
    o, r = tmp_path / "o.md", tmp_path / "r.md"
    o.write_text(half, encoding="utf-8")
    r.write_text(RESOLVED, encoding="utf-8")
    argv = [sys.executable, str(SCRIPT), "F224", "fixed whole"]
    done = subprocess.run(
        [*argv, "--open-file", str(o), "--resolved-file", str(r)], capture_output=True, text=True
    )
    assert done.returncode == 0, done.stderr
    assert "**Status:** fixed whole · **Owner:** the liaison" in r.read_text(encoding="utf-8")
    assert "the status it replaced: our half done 2026-12-16, open upstream\n" in done.stdout


def test_a_bolded_word_alone_does_not_keep_the_old_status(tmp_path: Path) -> None:
    word = OPEN.replace("**Status:** open, upstream's.", "**Status:** **open**; ours, not begun.")
    code, err, _, new_resolved = _run(tmp_path, word, "F224", "fixed in 0.48.72.")
    assert code == 0, err
    assert "**Status:** fixed in 0.48.72.\n" in new_resolved
    assert "not begun" not in new_resolved


@pytest.mark.parametrize(
    "asset",
    ["Asset\n`assets/clingen_dosage_daily_rows`.", "Asset [`assets/x`](../assets/x/README.md)."],
)
def test_an_asset_on_the_next_line_or_linked_is_kept(tmp_path: Path, asset: str) -> None:
    # F220's line breaks between the word and the path; F338's old one linked it.
    text = OPEN.replace("open, upstream's.", f"open; upstream's (to the liaison). {asset}")
    code, err, _, new_resolved = _run(tmp_path, text, "F224", "closed ·")
    assert code == 0, err
    assert f"**Status:** closed · {asset}" in new_resolved
