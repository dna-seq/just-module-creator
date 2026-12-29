"""The release's shell steps against a throwaway origin: the push race, and the detached run.

`scripts/push_main.sh` runs here for real against a bare repository a second clone pushes to. Only
what it would start is stubbed: the suite, the polygon rehearsal, and `uv`, which records what was
asked of it. No test here reaches this repository's remote (desk #1516).
"""

from __future__ import annotations

import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
DETACHED = SCRIPTS / "detached.sh"

UV = f"""#!/usr/bin/env bash
echo "uv $*" >>"$CALLS"
case "$*" in
*tests_for.py) exec "{sys.executable}" scripts/tests_for.py ;;
*pytest*) exit "${{PYTEST_RC:-0}}" ;;
esac
"""
SUITE = '#!/usr/bin/env bash\necho "suite $*" >>"$CALLS"\nexit "${SUITE_RC:-0}"\n'


def _git(where: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(where), *args], capture_output=True, text=True)
    assert done.returncode == 0, f"git {args}: {done.stderr}"
    return done.stdout.strip()


def _write(root: Path, files: dict[str, str]) -> None:
    for name, text in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")


def _commit(where: Path, files: dict[str, str], message: str) -> str:
    _write(where, files)
    _git(where, "add", *files)
    _git(where, "commit", "-q", "-m", message)
    return _git(where, "rev-parse", "HEAD")


class Race:
    """A release clone one bump ahead, and a peer that pushed first."""

    def __init__(self, tmp: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        for name in ("user.name", "user.email"):
            monkeypatch.setenv(f"GIT_CONFIG_KEY_{name == 'user.email':d}", name)
            monkeypatch.setenv(f"GIT_CONFIG_VALUE_{name == 'user.email':d}", "t@example.org")
        monkeypatch.setenv("GIT_CONFIG_COUNT", "2")
        self.origin, self.here, self.peer = tmp / "origin.git", tmp / "here", tmp / "peer"
        self.calls = tmp / "calls"
        self.calls.touch()
        subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(self.origin)], check=True)
        subprocess.run(["git", "clone", "-q", str(self.origin), str(self.here)], check=True)
        _git(self.here, "checkout", "-q", "-B", "main")
        (self.here / "scripts").mkdir()
        for name in ("push_main.sh", "tests_for.py"):
            shutil.copy(SCRIPTS / name, self.here / "scripts" / name)
        version = {
            "pyproject.toml": 'version = "0.48.71"\n',
            ".claude-plugin/plugin.json": '{"version": "0.48.71"}\n',
            ".codex-plugin/plugin.json": '{"version": "0.48.71"}\n',
        }
        base = {
            **version,
            "scripts/suite.sh": SUITE,
            "tests/test_x.py": 'FIXTURE = "fto_bmi"\n',
            "docs/seats/LEAD_NOTES.md": "notes\n",
        }
        _write(self.here, base)
        (self.here / "scripts" / "suite.sh").chmod(0o755)
        _git(self.here, "add", ".")
        _git(self.here, "commit", "-q", "-m", "base")
        _git(self.here, "push", "-q", "origin", "main")
        subprocess.run(["git", "clone", "-q", str(self.origin), str(self.peer)], check=True)
        bumped = {name: text.replace("0.48.71", "0.48.72") for name, text in version.items()}
        self.bump = _commit(self.here, bumped, "Release 0.48.72")
        shims = tmp / "bin"
        _write(shims, {"uv": UV})
        (shims / "uv").chmod(0o755)
        self.env = {
            **os.environ,
            "PATH": f"{shims}:{os.environ['PATH']}",
            "CALLS": str(self.calls),
        }

    def peer_pushes(self, files: dict[str, str]) -> str:
        sha = _commit(self.peer, files, "a peer's commit")
        _git(self.peer, "push", "-q", "origin", "main")
        return sha

    def push(self, **env: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [str(self.here / "scripts" / "push_main.sh"), "0.48.72", self.bump],
            capture_output=True,
            text=True,
            env={**self.env, **env},
        )

    def on_origin(self, sha: str) -> bool:
        argv = ["git", "-C", str(self.origin), "merge-base", "--is-ancestor", sha, "main"]
        return subprocess.run(argv, capture_output=True).returncode == 0


@pytest.fixture
def race(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Race:
    return Race(tmp_path, monkeypatch)


def test_a_peers_notes_owe_only_the_tests_that_read_documents(race: Race) -> None:
    theirs = race.peer_pushes({"docs/seats/TESTER_NOTES.md": "x\n", "assets/new_probe/a.md": "x\n"})
    done = race.push()
    assert done.returncode == 0, done.stdout + done.stderr
    assert race.on_origin(race.bump) and race.on_origin(theirs)
    # The commit to tag is the one origin holds, and nothing else is on stdout.
    assert done.stdout.strip() == _git(race.origin, "rev-parse", "main")
    calls = race.calls.read_text()
    assert "pytest -q -n 4 tests/test_manuscript.py tests/test_skills.py\n" in calls
    assert "suite" not in calls and "release_check" not in calls


def test_a_new_probe_directory_owes_nothing(race: Race) -> None:
    race.peer_pushes({"assets/new_probe/README.md": "x\n"})
    done = race.push()
    assert done.returncode == 0 and race.on_origin(race.bump), done.stderr
    assert "no test reads what came in" in done.stderr
    assert "tests_for.py" in race.calls.read_text() and "pytest" not in race.calls.read_text()


@pytest.mark.parametrize("path", ["src/pkg/a.py", "uv.lock", "assets/fto_bmi/variants.csv"])
def test_anything_a_test_could_read_owes_the_suite_and_a_rehearsal(race: Race, path: str) -> None:
    race.peer_pushes({path: "x\n", "docs/a.md": "x\n"})
    done = race.push()
    assert done.returncode == 0 and race.on_origin(race.bump), done.stdout + done.stderr
    calls = race.calls.read_text()
    assert "suite --inline -n 8\n" in calls and "release_check.py" in calls


@pytest.mark.parametrize(
    ("path", "failing"), [("src/a.py", "SUITE_RC"), ("docs/a.md", "PYTEST_RC")]
)
def test_a_failure_on_the_merge_pushes_nothing(race: Race, path: str, failing: str) -> None:
    race.peer_pushes({path: "x\n"})
    done = race.push(**{failing: "1"})
    assert done.returncode == 1 and "failed on the merge" in done.stderr
    assert not race.on_origin(race.bump)


def test_a_conflict_is_backed_out(race: Race) -> None:
    race.peer_pushes({"pyproject.toml": 'version = "0.48.99"\n'})
    done = race.push()
    assert done.returncode == 1 and "does not merge here" in done.stderr
    assert _git(race.here, "rev-parse", "HEAD") == race.bump
    assert _git(race.here, "status", "--porcelain") == ""


def test_a_file_moved_out_of_the_source_is_a_source_change(race: Race) -> None:
    race.peer_pushes({"src/used.py": "x\n"})
    _git(race.here, "pull", "-q", "--no-rebase", "--no-edit", "origin", "main")
    race.bump = _git(race.here, "rev-parse", "HEAD")
    (race.peer / "assets" / "moved").mkdir(parents=True)
    _git(race.peer, "mv", "src/used.py", "assets/moved/used.py")
    _git(race.peer, "commit", "-q", "-m", "moved")
    _git(race.peer, "push", "-q", "origin", "main")
    done = race.push()
    assert done.returncode == 0, done.stderr
    assert "suite --inline" in race.calls.read_text()


def test_another_sessions_merge_in_progress_is_left_alone(race: Race) -> None:
    _git(race.here, "checkout", "-q", "-b", "side", "HEAD~1")
    _commit(race.here, {"docs/seats/LEAD_NOTES.md": "side\n"}, "side")
    _git(race.here, "checkout", "-q", "main")
    race.bump = _commit(race.here, {"docs/seats/LEAD_NOTES.md": "main\n"}, "main's line")
    race.peer_pushes({"docs/a.md": "x\n"})
    subprocess.run(["git", "-C", str(race.here), "merge", "-q", "side"], capture_output=True)
    _write(race.here, {"docs/seats/LEAD_NOTES.md": "resolved by hand\n"})
    _git(race.here, "add", "docs/seats/LEAD_NOTES.md")
    done = race.push()
    assert done.returncode == 1 and "merge in progress" in done.stderr
    assert _git(race.here, "show", ":docs/seats/LEAD_NOTES.md") == "resolved by hand"
    assert _git(race.here, "rev-parse", "--verify", "MERGE_HEAD")


def test_a_commit_made_after_the_tests_is_not_pushed_untested(race: Race) -> None:
    """Another session commits on the shared main after the release was tested."""
    late = _commit(race.here, {"src/late.py": "x\n"}, "not the release's")
    done = race.push()
    assert done.returncode == 0 and race.on_origin(race.bump), done.stderr
    assert not race.on_origin(late) and race.calls.read_text() == ""


def test_a_merge_that_takes_such_a_commit_along_tests_it(race: Race) -> None:
    late = _commit(race.here, {"src/late.py": "x\n"}, "not the release's")
    race.peer_pushes({"docs/a.md": "x\n"})
    done = race.push()
    assert done.returncode == 0 and race.on_origin(late), done.stderr
    assert "suite --inline" in race.calls.read_text()


def test_a_refusal_that_is_no_race_stops_at_once(race: Race) -> None:
    hook = race.origin / "hooks" / "pre-receive"
    hook.write_text("#!/bin/sh\nexit 1\n")
    hook.chmod(0o755)
    done = race.push()
    assert done.returncode == 1 and "not because a peer pushed first" in done.stderr
    assert race.calls.read_text() == ""


def test_every_test_that_reads_the_documents_is_listed() -> None:
    """The subset is only sound while it names every reader of `docs/`."""
    listed = re.search(r"DOC_READERS = \((.*?)\)", (SCRIPTS / "tests_for.py").read_text())
    assert listed is not None
    ours = re.compile(r"(?:REPO|ROOT|SKILLS\.parent)\s*/\s*\"docs|glob\(\s*\"docs/")
    here = Path(__file__).name
    readers = {
        f"tests/{path.name}"
        for path in (REPO / "tests").glob("*.py")
        if path.name != here and ours.search(path.read_text(encoding="utf-8"))
    }
    assert "tests/test_skills.py" in readers, "the instrument lost the reader it was built on"
    assert readers == set(re.findall(r'"([^"]+)"', listed.group(1)))


def _detached(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(DETACHED), *args], capture_output=True, text=True, timeout=60)


@pytest.mark.parametrize("code", [0, 3])
def test_a_detached_run_answers_with_the_commands_own_code(tmp_path: Path, code: int) -> None:
    stem = str(tmp_path / "run")
    done = _detached("run", stem, "bash", "-c", f"echo said it; exit {code}")
    assert done.returncode == code and "said it" in done.stdout
    again = _detached("wait", stem)
    assert again.returncode == code and "said it" in again.stdout
    assert _detached("run", stem, "true").returncode == 2, "a used stem would mix two runs"


def test_the_run_outlives_a_wait_killed_as_soon_as_it_is_named(tmp_path: Path) -> None:
    """Five times: STEM.pid used to appear before the run had left the waiter's group, and a kill
    in that window took both (22 of 40 in the audit of 2026-12-30)."""
    go = tmp_path / "go"
    script = f"until [ -e {go} ]; do sleep 0.1; done; echo finished; exit 5"
    stems = [tmp_path / f"run{n}" for n in range(5)]
    for stem in stems:
        waiter = subprocess.Popen(
            [str(DETACHED), "run", str(stem), "bash", "-c", script],
            stdout=subprocess.DEVNULL,
            start_new_session=True,
        )
        named = Path(f"{stem}.pid")
        deadline = time.monotonic() + 60
        while not named.exists() and time.monotonic() < deadline:
            time.sleep(0.001)
        assert named.exists(), "the run never started"
        os.killpg(waiter.pid, signal.SIGKILL)  # a client's timeout takes the whole group
        waiter.wait()
    assert not any(Path(f"{stem}.exit").exists() for stem in stems)
    go.touch()
    for stem in stems:
        done = _detached("wait", str(stem))
        assert done.returncode == 5 and "finished" in done.stdout


@pytest.mark.parametrize("pid", ["gone", "reused"])
def test_a_run_that_died_is_no_verdict(tmp_path: Path, pid: str) -> None:
    gone = subprocess.Popen(["true"])
    gone.wait()
    # A reused pid is alive and started at another moment than the run did.
    number = gone.pid if pid == "gone" else os.getpid()
    (tmp_path / "run.pid").write_text(f"{number} 1\n")
    (tmp_path / "run.log").write_text("half a suite\n")
    done = _detached("wait", str(tmp_path / "run"))
    assert done.returncode == 99 and "NO VERDICT" in done.stderr
