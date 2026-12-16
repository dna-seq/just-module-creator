"""Start the MCP server from an environment whose files are all there (F265).

Both plugin manifests run this file by path, with the standard library only: it runs before the
environment it checks exists, under whatever Python `uv run --no-project` finds, so it imports
nothing of ours.

Why it exists: a host stops its servers when a session ends, and Claude Code gives a start 30 s,
both well inside a cold install. uv writes a package's `.dist-info` before its large files have
arrived, and from then on takes the package for installed: every later `uv run`, `uv sync` and
`uv sync --check` says there is nothing to do (astral-sh/uv#21968, uv's half; this is our
mitigation). The server then dies at import, or starts and fails inside a tool (`PyDataFrame is
not defined` from a polars without its engine).

So, four things, measured on real interrupted installs (2026-12-15, `docs/CHANGELOG.md`):

1. uv runs in a session of its own, writing to a log this process relays. A host that gives up
   stops this process and its group; the install goes on and finishes, so the next start finds it
   whole instead of cutting it short again.
2. After uv's own sync, every file each package's `RECORD` lists is checked for presence and size,
   and a package that comes up short is reinstalled (`--reinstall-package`: a plain sync repairs
   none of these). Sizes, not hashes: a size walk found the same packages as a sha256 walk on six
   real kills, in a tenth of a second. It says nothing of a file changed at the same length.
3. Bytecode is compiled in that same detached install, not by the server's first import.
4. An environment with no `pyvenv.cfg` is rebuilt: uv takes one for usable and the server then
   cannot import itself.

`launch.py prepare` does all but serve, and exits: the warm-up the README gives.
"""

from __future__ import annotations

import csv
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
# `--compile-bytecode` moves the first import's cost into the detached install: a fresh environment's
# first start took 217 s under load without it and 12 s with it; the compile is 0.3 s once done.
SYNC = ["uv", "sync", "--project", str(PROJECT), "--no-dev", "--inexact", "--compile-bytecode"]
SERVE = ["uv", "run", "--project", str(PROJECT), "--no-dev", "--no-sync", "just-module-creator"]


def say(message: str) -> None:
    """One line to stderr (stdout is the JSON-RPC stream); a host that hung up is not an error."""
    try:
        sys.stderr.write("just-module-creator: " + message + "\n")
        sys.stderr.flush()
    except OSError:
        pass


def environment() -> Path:
    """The project's environment, where uv itself would put it."""
    return PROJECT / os.environ.get("UV_PROJECT_ENVIRONMENT", ".venv")


def incomplete_packages(env: Path) -> list[str]:
    """The installed packages with a file missing or of another size than their `RECORD` says."""
    short = set()
    installed = [*env.glob("lib/python*/site-packages/*.dist-info")]
    installed += env.glob("Lib/site-packages/*.dist-info")  # Windows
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


def _relay(log: Path, offset: int) -> int:
    """Copy what uv wrote since `offset` to stderr; return the new offset."""
    try:
        with log.open("rb") as handle:
            handle.seek(offset)
            chunk = handle.read()
    except OSError:
        return offset
    if chunk:
        try:
            sys.stderr.write(chunk.decode("utf-8", "replace"))
            sys.stderr.flush()
        except OSError:
            pass
    return offset + len(chunk)


def sync(*extra: str) -> int:
    """`uv sync` detached from this process, so a host that stops us does not stop the install.

    uv's own lock serialises two starts; the second waits for the first's install and finds it
    done. Its output goes to a log outside the plugin copy (Codex fingerprints every file there but
    `.venv`, and a new file would void the author's hook approval, F266) and is relayed to stderr.
    """
    key = hashlib.sha256(str(PROJECT).encode()).hexdigest()[:12]
    log = Path(tempfile.gettempdir()) / ("just-module-creator-sync-" + key + "-" + str(os.getpid()) + ".log")
    with log.open("wb") as out:
        child = subprocess.Popen(
            [*SYNC, *extra],
            stdin=subprocess.DEVNULL,
            stdout=out,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
    offset = 0
    while child.poll() is None:
        time.sleep(0.2)
        offset = _relay(log, offset)
    _relay(log, offset)
    log.unlink(missing_ok=True)
    return child.returncode


def prepare(env: Path) -> int:
    """Sync, then repair what an interrupted install left. Returns uv's exit code."""
    if env.is_dir() and not (env / "pyvenv.cfg").is_file():
        say("the environment at " + str(env) + " has no pyvenv.cfg; rebuilding it")
        shutil.rmtree(env)
    code = sync()
    if code:
        return code
    short = incomplete_packages(env)
    if not short:
        return 0
    say("an earlier install was cut short; reinstalling " + ", ".join(short))
    code = sync(*[arg for name in short for arg in ("--reinstall-package", name)])
    if code:
        return code
    still = incomplete_packages(env)
    if still:
        # Started anyway: a `RECORD` that is itself wrong must not take a working install down.
        say(
            "still incomplete after a reinstall: " + ", ".join(still) + ". Tools that use them may"
            " fail. Try: " + " ".join([*SYNC, "--no-cache", "--reinstall"])
        )
    return 0


def main(arguments: list[str]) -> int:
    """Prepare the environment, then become the server (or stop, for `prepare`)."""
    code = prepare(environment())
    if code:
        say("uv could not install the dependencies (exit " + str(code) + "); its message is above")
        return code
    if arguments == ["prepare"]:
        say("the environment is complete")
        return 0
    command = [*SERVE, *arguments]
    if os.name == "nt":  # no exec there: the parent would exit and the host would see a dead server
        return subprocess.run(command, check=False).returncode
    os.execvp(command[0], command)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
