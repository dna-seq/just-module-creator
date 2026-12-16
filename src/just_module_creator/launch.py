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

1. The preparation (this file again, as `launch.py prepare`) runs in a session of its own. A host
   that gives up stops this process and its group; the install, the repair and the compile go on,
   so the next start finds them done instead of cutting them short again.
2. After uv's own sync, every file each package's `RECORD` lists is checked for presence and size,
   and a package that comes up short is reinstalled (`--reinstall-package`: a plain sync repairs
   none of these). Sizes, not hashes: a size walk found the same packages as a sha256 walk on six
   real kills, in a tenth of a second. It says nothing of a file changed at the same length.
3. Bytecode is compiled there too, not by the server's first import, and only when the installed
   packages changed: uv rereads every file each time it is asked, which took 19 s of Claude Code's
   30 on a cold page cache.
4. An environment with no `pyvenv.cfg` after a sync is rebuilt: uv takes one for usable and the
   server then cannot import itself.

`launch.py prepare` by hand is the warm-up the README gives.
"""

from __future__ import annotations

import csv
import hashlib
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[2]
SYNC = ["uv", "sync", "--project", str(PROJECT), "--no-dev", "--inexact"]
SERVE = ["uv", "run", "--project", str(PROJECT), "--no-dev", "--no-sync", "just-module-creator"]
#: Inside the environment, so it goes when the environment goes, and Codex does not fingerprint it.
COMPILED = ".jmc-compiled"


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


def installed_packages(env: Path) -> list[Path]:
    """Every installed package's `.dist-info` folder, in a stable order."""
    found = [*env.glob("lib/python*/site-packages/*.dist-info")]
    found += env.glob("Lib/site-packages/*.dist-info")  # Windows
    return sorted(found)


def incomplete_packages(env: Path) -> list[str]:
    """The installed packages with a file missing or of another size than their `RECORD` says."""
    short = set()
    for info in installed_packages(env):
        name = re.sub(r"[-_.]+", "-", info.name.split("-")[0]).lower()
        try:
            with (info / "RECORD").open(newline="", encoding="utf-8") as record:
                text = record.read()
            rows = list(csv.reader(io.StringIO(text, newline="")))
            # A cut RECORD (F283) is empty, stops mid-row, or stops before the row naming itself.
            # One cut exactly between two later rows still reads as whole: nothing here tells.
            whole = text.endswith("\n") and all(len(row) == 3 for row in rows)
            listed = {row[0].replace("\\", "/") for row in rows if row}
            if not whole or info.name + "/RECORD" not in listed:
                raise ValueError("a cut RECORD")
            if any((info.parent / p).stat().st_size != int(size) for p, _, size in rows if size):
                short.add(name)
        except (OSError, ValueError):  # no RECORD, a cut one, or a file it lists is not there
            short.add(name)
    return sorted(short)


def sync(*extra: str) -> int:
    """`uv sync`, with everything it says on stderr."""
    return subprocess.run(
        [*SYNC, *extra], stdin=subprocess.DEVNULL, stdout=sys.stderr, check=False
    ).returncode


def compile_once(env: Path) -> None:
    """Compile bytecode unless this exact set of installed packages was compiled before."""
    state = [info.name + " " + str(info.stat().st_mtime_ns) for info in installed_packages(env)]
    key = hashlib.sha256("\n".join(state).encode()).hexdigest()
    marker = env / COMPILED
    if marker.is_file() and marker.read_text(encoding="utf-8") == key:
        return
    if sync("--compile-bytecode") == 0:
        marker.write_text(key, encoding="utf-8")


def prepare(env: Path) -> int:
    """Sync, then repair what an interrupted install left. Returns uv's exit code."""
    code = sync()
    if code == 0 and not (env / "pyvenv.cfg").is_file():
        # Judged after a sync, never before: uv makes the folder some 100 ms ahead of this file,
        # and a start judging in that window deleted another start's install (3 of 3 aimed runs).
        # uv's lock has made us wait for any other install by the time this runs.
        say("the environment at " + str(env) + " has no pyvenv.cfg; rebuilding it")
        shutil.rmtree(env)
        code = sync()
    if code:
        return code
    short = still = incomplete_packages(env)
    if short:
        say("an earlier install was cut short; reinstalling " + ", ".join(short))
        code = sync(*[arg for name in short for arg in ("--reinstall-package", name)])
        if code:
            return code
        still = incomplete_packages(env)
        if still:
            # Started anyway: a `RECORD` that is itself wrong must not take a working install down.
            say(
                "still incomplete after a reinstall: " + ", ".join(still) + ". Tools that use them"
                " may fail. Try: " + " ".join([*SYNC, "--no-cache", "--reinstall"])
            )
    compile_once(env)
    if not still:
        say("the environment is complete")
    return 0


def prepare_detached() -> int:
    """Run `prepare` in a session of its own, relaying what it says; return its exit code.

    It writes to a file with no name, not to our stderr: a host that hangs up closes that pipe, and
    uv would die on its next line. Nothing is left in the plugin copy, where Codex fingerprints
    every file but `.venv` and a new one would void the author's hook approval (F266).
    """
    command = [sys.executable, "-I", str(Path(__file__).resolve()), "prepare"]
    if os.name == "nt":  # no sessions and no `pread` there: the plain way, unprotected
        return subprocess.run(
            command, stdin=subprocess.DEVNULL, stdout=sys.stderr, check=False
        ).returncode
    with tempfile.TemporaryFile() as log:
        child = subprocess.Popen(
            command, stdin=subprocess.DEVNULL, stdout=log, stderr=log, start_new_session=True
        )
        offset, running = 0, True
        while running:
            try:
                child.wait(timeout=0.1)
                running = False
            except subprocess.TimeoutExpired:
                pass
            chunk = os.pread(log.fileno(), 1 << 20, offset)
            offset += len(chunk)
            sys.stderr.write(chunk.decode("utf-8", "replace"))
            sys.stderr.flush()
    return child.returncode


def main(arguments: list[str]) -> int:
    """Prepare the environment, then become the server (or stop, for `prepare`)."""
    if arguments == ["prepare"]:
        return prepare(environment())
    code = prepare_detached()
    if code:
        say("uv could not install the dependencies (exit " + str(code) + "); its message is above")
        return code
    command = [*SERVE, *arguments]
    if os.name == "nt":  # no exec there: the parent would exit and the host would see a dead server
        return subprocess.run(command, check=False).returncode
    os.execvp(command[0], command)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
