"""`scripts/integration_ledger.py` against a throwaway upstream: what counts as accounted for (D4).

The script reads a sibling checkout through `git show`; here the checkout is a temporary repository
and the ledger a temporary file, so no test reads `../just-dna-format` or `../just-dna-registry`.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "scripts" / "integration_ledger.py"

NOTE = """# Integrating registry 0.39

## 1. The one break: the contract handshake

Asked for as S37. Gaps V3 and V13 change a routed answer.
"""


def _upstream(tmp_path: Path) -> tuple[Path, str]:
    """A git repository holding the note, committed once; returns it and the commit's sha."""
    repo = tmp_path / "upstream"
    (repo / "docs").mkdir(parents=True)
    (repo / "docs" / "INTEGRATION_0_39.md").write_text(NOTE, encoding="utf-8")
    git = ["git", "-C", str(repo), "-c", "user.name=t", "-c", "user.email=t@example.org"]
    subprocess.run([*git, "init", "-q"], check=True)
    subprocess.run([*git, "add", "docs/INTEGRATION_0_39.md"], check=True)
    subprocess.run([*git, "commit", "-q", "-m", "note"], check=True)
    sha = subprocess.run(
        [*git, "rev-parse", "HEAD"], check=True, capture_output=True, text=True
    ).stdout.strip()
    return repo, sha


def _run(repo: Path, ledger: Path, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "0.39", "--upstream-dir", str(repo), "--ledger", str(ledger)]
        + list(extra),
        capture_output=True,
        text=True,
    )


def _ledger(tmp_path: Path, read_at: str, body: str) -> Path:
    path = tmp_path / "REGISTRY_0_39.md"
    path.write_text(f"# Ledger\n\nRead at: `{read_at}`\n\n{body}\n", encoding="utf-8")
    return path


def test_a_registry_ledger_read_at_a_commit_must_name_every_verified_gap(tmp_path: Path) -> None:
    repo, sha = _upstream(tmp_path)
    ledger = _ledger(
        tmp_path,
        sha,
        "Integrating registry 0.39\n| 1. The one break: the contract handshake | S37 | V3 |",
    )

    result = _run(repo, ledger, "--upstream", "registry")

    assert "2 headings, 3 ids" in result.stdout, result.stdout + result.stderr
    assert "id not in the ledger: V13" in result.stdout
    assert "id not in the ledger: V3" not in result.stdout
    assert result.returncode == 1


def test_a_registry_ledger_naming_everything_and_owing_nothing_passes(tmp_path: Path) -> None:
    repo, sha = _upstream(tmp_path)
    ledger = _ledger(
        tmp_path,
        sha[:7],
        "Integrating registry 0.39\n| 1. The one break: the contract handshake | S37 | V3 | V13 |",
    )

    result = _run(repo, ledger, "--upstream", "registry")

    assert "missing: 0 heading(s), 0 id(s); owed: 0 row(s)" in result.stdout, result.stdout
    assert result.returncode == 0


def test_an_owed_row_keeps_the_minor_unadopted(tmp_path: Path) -> None:
    repo, sha = _upstream(tmp_path)
    ledger = _ledger(
        tmp_path,
        sha,
        "Integrating registry 0.39\n| 1. The one break: the contract handshake | S37 | V3 |\n"
        "| V13 | owed: RM999 |",
    )

    result = _run(repo, ledger, "--upstream", "registry")

    assert "owed: 1 row(s)" in result.stdout, result.stdout
    assert result.returncode == 1


def test_a_row_pointing_at_owed_work_elsewhere_is_counted_and_a_denial_is_not(
    tmp_path: Path,
) -> None:
    """A state cell reading "owed there" or "owed above" is owed: 0.15's ledgers carried eight
    such rows past an `owed:`-only match. "none owed" and "not owed by ..." are not."""
    repo, sha = _upstream(tmp_path)
    ledger = _ledger(
        tmp_path,
        sha,
        "Integrating registry 0.39\n| 1. The one break: the contract handshake | S37 | V3 |\n"
        "| V13 | yes | see the S37 row | owed there |\n"
        "| a behaviour | yes | a dossier | carried in the dossier; SYMPTOMS owed above |\n"
        "| a title | yes | per row below | carried: per row below, none owed |\n"
        "| a cap | yes, deferred | pyproject.toml | a later call, not owed by this adoption |",
    )

    result = _run(repo, ledger, "--upstream", "registry")

    assert "owed: 2 row(s)" in result.stdout, result.stdout
    assert "owed there" in result.stdout and "SYMPTOMS owed above" in result.stdout
    assert result.returncode == 1


def test_the_format_upstream_does_not_count_v_ids(tmp_path: Path) -> None:
    repo, sha = _upstream(tmp_path)
    ledger = _ledger(
        tmp_path,
        sha,
        "Integrating registry 0.39\n| 1. The one break: the contract handshake | S37 |",
    )

    result = _run(repo, ledger)

    assert "2 headings, 1 ids" in result.stdout, result.stdout + result.stderr
    assert result.returncode == 0
