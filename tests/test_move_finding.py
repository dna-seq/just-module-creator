"""`scripts/move_finding.py` moves one finding and refuses to carry another (desk #809).

The slip it exists for: a helper that cut at the next `---` swept eleven open findings into
`previous_issues.md` with F225, because F225 had no separator (9a5ce09, put back in 36c75bb).
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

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


def test_refusals_without_an_open_status_or_already_resolved(tmp_path: Path) -> None:
    closed = OPEN.replace("**Status:** open, upstream's.", "**Status:** waiting.")
    code, err, new_open, _ = _run(tmp_path, closed, "F224", "fixed")
    assert code == 1 and "no `**Status:** open` line" in err and new_open == closed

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
