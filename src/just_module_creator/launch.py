"""Start the MCP server from an environment whose files are all there (F265).

Both plugin manifests run this file by path, with the standard library only: it runs before the
environment it checks exists, under whatever Python `uv run --no-project` finds, so it imports
nothing of ours and keeps to syntax an old Python reads.

Why it exists: a host stops its servers when a session ends, even while `uv` is still copying the
first install. uv writes a package's `.dist-info` before its large files have arrived, and from
then on takes the package for installed: every later `uv run` and `uv sync --check` says there is
nothing to do (astral-sh/uv#21968). The server then dies at import, or starts and fails inside a
tool. So after uv's own sync, every file each package's `RECORD` lists is checked for presence and
size, and a package that comes up short is reinstalled.

The check is of sizes, not hashes, and only of files that `RECORD` gives a size. It says nothing
of a file whose bytes changed at the same length.
"""

from __future__ import annotations

import csv
import os
import re
import subprocess
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
SYNC = ["uv", "sync", "--project", str(PROJECT), "--no-dev", "--inexact"]
SERVE = ["uv", "run", "--project", str(PROJECT), "--no-dev", "--no-sync", "just-module-creator"]


def say(message: str) -> None:
    """One line to stderr: stdout is the JSON-RPC stream."""
    sys.stderr.write("just-module-creator: " + message + "\n")
    sys.stderr.flush()


def incomplete_packages(environment: Path) -> list[str]:
    """The installed packages with a file missing or of another size than their `RECORD` says."""
    short = set()
    installed = [*environment.glob("lib/python*/site-packages/*.dist-info")]
    installed += environment.glob("Lib/site-packages/*.dist-info")  # Windows
    for info in installed:
        name = re.sub(r"[-_.]+", "-", info.name.split("-")[0]).lower()
        try:
            with (info / "RECORD").open(newline="", encoding="utf-8") as record:
                rows = [row for row in csv.reader(record) if len(row) == 3 and row[2]]
            if any((info.parent / path).stat().st_size != int(size) for path, _, size in rows):
                short.add(name)
        except (OSError, ValueError):  # no RECORD, half a RECORD, or a file it lists is not there
            short.add(name)
    return sorted(short)


def sync(*extra: str) -> int:
    """`uv sync` with the host's stdin left alone and everything uv says on stderr."""
    return subprocess.run(
        [*SYNC, *extra], stdin=subprocess.DEVNULL, stdout=sys.stderr, check=False
    ).returncode


def prepare(environment: Path) -> int:
    """Sync, then reinstall what an interrupted install left incomplete. Returns uv's exit code."""
    code = sync()
    if code:
        return code
    short = incomplete_packages(environment)
    if not short:
        return 0
    say("an earlier install was cut short; reinstalling " + ", ".join(short))
    code = sync(*[arg for name in short for arg in ("--reinstall-package", name)])
    if code:
        return code
    still = incomplete_packages(environment)
    if still:
        # Started anyway, once: a `RECORD` that is itself wrong must not take a working install down.
        say(
            "still incomplete after a reinstall: " + ", ".join(still) + ". Tools that use them may"
            " fail. Try: " + " ".join([*SYNC, "--no-cache", "--reinstall"])
        )
    return 0


def main(arguments: list[str]) -> int:
    """Prepare the environment, then become the server."""
    environment = Path(os.environ.get("UV_PROJECT_ENVIRONMENT") or ".venv")
    code = prepare(PROJECT / environment)
    if code:
        say("uv could not install the dependencies (exit " + str(code) + "); its message is above")
        return code
    command = [*SERVE, *arguments]
    if os.name == "nt":  # no exec there: the parent would exit and the host would see a dead server
        return subprocess.run(command, check=False).returncode
    os.execvp(command[0], command)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
