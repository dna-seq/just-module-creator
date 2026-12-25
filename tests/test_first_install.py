"""A first install cut short must not stay broken (F265).

uv writes a package's `.dist-info` before its large files have arrived, and from then on takes it
for installed: `uv sync` and `uv run` do nothing, the server dies at import or fails inside a tool
(`PyDataFrame is not defined`). Every host starts the server through `launch.py`, which checks each
package's `RECORD` and reinstalls what came up short. The first test holds that check to a tree
built here; the second cuts a real install short and then compiles a real module through the
command the Codex manifest declares.
"""

from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

import pytest

from just_module_creator import launch

REPO = Path(__file__).resolve().parent.parent
CODEX_MANIFEST = REPO / ".codex-plugin" / "plugin.json"
LAUNCHER = "src/just_module_creator/launch.py"
FTO_BMI = REPO / "assets" / "fto_bmi"


def _package(site: Path, name: str, files: dict[str, bytes], record: dict[str, int] | None) -> None:
    """One installed package: its files, and a `RECORD` with `record`'s sizes (None: none)."""
    info = site / f"{name}-1.0.dist-info"
    info.mkdir(parents=True)
    for path, body in files.items():
        (site / path).parent.mkdir(parents=True, exist_ok=True)
        (site / path).write_bytes(body)
    if record is not None:
        rows = [f"{path},sha256=x,{size}" for path, size in record.items()]
        rows.append(f"{info.name}/RECORD,,")  # RECORD lists itself with no size
        (info / "RECORD").write_text("\n".join(rows) + "\n")


def test_the_walk_names_exactly_the_packages_an_interrupted_install_left_short(tmp_path: Path):
    site = tmp_path / "lib" / "python3.14" / "site-packages"
    _package(site, "whole", {"whole/a.py": b"x = 1\n"}, {"whole/a.py": 6})
    _package(site, "Missing_File", {}, {"missing_file/_engine.so": 60497912})
    _package(site, "truncated", {"truncated/_rt.so": b"\0" * 1000}, {"truncated/_rt.so": 180192520})
    _package(site, "no.record", {"no_record/__init__.py": b""}, None)

    assert launch.incomplete_packages(tmp_path) == ["missing-file", "no-record", "truncated"]
    assert launch.incomplete_packages(tmp_path / "absent") == []


def test_a_cut_record_is_not_a_complete_one(tmp_path: Path):
    """F283: the file a cut `RECORD` no longer lists is gone, and only the cut can say so."""
    site = tmp_path / "lib" / "python3.14" / "site-packages"
    _package(site, "certifi", {"certifi/a.py": b"x"}, {"certifi/a.py": 1, "certifi/cacert.pem": 9})
    (site / "certifi" / "cacert.pem").write_bytes(b"123456789")
    record = site / "certifi-1.0.dist-info" / "RECORD"
    full = record.read_text()
    assert launch.incomplete_packages(tmp_path) == []

    (site / "certifi" / "cacert.pem").unlink()
    first_row = full.index("\n") + 1
    for cut in ("", full[:first_row], full[: first_row + 12]):  # emptied, between rows, mid-row
        record.write_text(cut)
        assert launch.incomplete_packages(tmp_path) == ["certifi"], repr(cut)


def test_the_all_clear_is_not_said_over_a_package_still_short(tmp_path: Path, monkeypatch, capsys):
    """F283: "still incomplete" was followed by "the environment is complete"."""
    site = tmp_path / "lib" / "python3.14" / "site-packages"
    _package(site, "short", {}, {"short/a.py": 6})
    (tmp_path / "pyvenv.cfg").write_text("home = /usr/bin\n")
    monkeypatch.setattr(launch, "sync", lambda *extra: 0)  # a reinstall that repairs nothing
    assert launch.prepare(tmp_path) == 0, "it starts anyway"
    said = capsys.readouterr().err
    assert "still incomplete after a reinstall: short" in said
    assert "the environment is complete" not in said

    (site / "short").mkdir()
    (site / "short" / "a.py").write_bytes(b"x = 1\n")
    assert launch.prepare(tmp_path) == 0
    assert "the environment is complete" in capsys.readouterr().err


def test_bytecode_is_compiled_once_per_set_of_packages(tmp_path: Path, monkeypatch):
    """uv rereads every file when asked to compile: 19 s of a host's 30 on a cold page cache.

    So a start that changed nothing must not ask, and one that installed something must.
    """
    asked: list[tuple[str, ...]] = []
    monkeypatch.setattr(launch, "sync", lambda *extra: asked.append(extra) or 0)
    site = tmp_path / "lib" / "python3.14" / "site-packages"
    _package(site, "whole", {}, {})

    launch.compile_once(tmp_path)
    launch.compile_once(tmp_path)
    assert asked == [("--compile-bytecode",)]

    _package(site, "added", {}, {})
    launch.compile_once(tmp_path)
    assert asked == [("--compile-bytecode",)] * 2


def test_a_folder_without_pyvenv_cfg_is_judged_only_after_a_sync(tmp_path: Path, monkeypatch):
    """Another start's install makes `.venv` about 100 ms before its `pyvenv.cfg`.

    Judged before syncing, that window read as a broken environment and the install in progress
    was deleted. After a sync, uv's lock has waited for it.
    """
    env = tmp_path / ".venv"
    env.mkdir()
    syncs: list[tuple[str, ...]] = []

    def other_install_finishes(*extra: str) -> int:
        syncs.append(extra)
        (env / "pyvenv.cfg").write_text("home = /usr/bin\n")
        return 0

    monkeypatch.setattr(launch, "sync", other_install_finishes)
    monkeypatch.setattr(launch, "compile_once", lambda _env: None)
    assert launch.prepare(env) == 0
    assert syncs == [()] and env.is_dir()

    (env / "pyvenv.cfg").unlink()
    (env / "stale").write_text("")
    syncs.clear()
    monkeypatch.setattr(launch, "sync", lambda *extra: syncs.append(extra) or 0)
    assert launch.prepare(env) == 0
    assert syncs == [(), ()], "a folder still without it after a sync is rebuilt"
    assert not (env / "stale").exists()


def _project_copy(tmp_path: Path) -> Path:
    """What an installed plugin needs to build and serve: the working tree's, not a commit's."""
    root = tmp_path / "plugin"
    shutil.copytree(REPO / "src", root / "src", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(REPO / ".codex-plugin", root / ".codex-plugin")
    for name in ("pyproject.toml", "uv.lock", "README.md", "LICENSE"):
        shutil.copy2(REPO / name, root / name)
    return root


def _cut_short(root: Path, env: dict[str, str]) -> None:
    """A cold `uv sync` killed as a host kills a session: the whole group, polars half in."""
    sync = subprocess.Popen(
        ["uv", "sync", "--no-dev"], cwd=root, env=env, start_new_session=True,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    deadline = time.monotonic() + 600
    while not list(root.glob(".venv/lib/python*/site-packages/polars_runtime_32*.dist-info")):
        assert sync.poll() is None, "the install ended before polars arrived; nothing was cut"
        assert time.monotonic() < deadline, "the install never reached polars"
        time.sleep(0.002)
    os.killpg(sync.pid, signal.SIGKILL)
    sync.wait()


def _call(
    proc: subprocess.Popen[str], log: Path, request_id: int, method: str, params: dict
) -> dict:
    assert proc.stdin and proc.stdout
    request = {"jsonrpc": "2.0", "id": request_id, "method": method, "params": params}
    proc.stdin.write(json.dumps(request) + "\n")
    proc.stdin.flush()
    for line in proc.stdout:
        message = json.loads(line)
        if message.get("id") == request_id:
            return message
    raise AssertionError(
        f"the server exited ({proc.wait()}) before answering {method}: {log.read_text()[-1500:]}"
    )


@pytest.mark.skipif(os.name == "nt", reason="the preparation is not detached on Windows")
def test_a_host_that_gives_up_does_not_stop_the_preparation(tmp_path: Path):
    """Claude Code stops a start at 30 s; the install must finish without it."""
    done = tmp_path / "done"
    root = tmp_path / "plugin"
    script = root / "src" / "just_module_creator" / "launch.py"
    script.parent.mkdir(parents=True)
    shutil.copy2(REPO / LAUNCHER, script)
    fake = tmp_path / "bin" / "uv"  # stands for a slow install: the detachment is what is tested
    fake.parent.mkdir()
    fake.write_text(f'#!/bin/sh\necho started >&2\nsleep 2\necho more >&2\ntouch "{done}"\n')
    fake.chmod(0o755)
    env = {**os.environ, "PATH": f"{fake.parent}{os.pathsep}{os.environ['PATH']}"}
    host = subprocess.Popen(
        [sys.executable, "-I", str(script), "stdio"], env=env, start_new_session=True,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True,
    )
    assert host.stderr
    assert host.stderr.readline() == "started\n"
    os.killpg(host.pid, signal.SIGKILL)
    host.wait()
    host.stderr.close()
    assert not done.exists(), "the install ended before the host gave up; nothing was tested"
    deadline = time.monotonic() + 60
    while not done.exists() and time.monotonic() < deadline:
        time.sleep(0.05)
    assert done.exists(), "stopping the host stopped the install"


@pytest.mark.skipif(shutil.which("uv") is None, reason="drives a real uv install")
def test_a_start_after_an_interrupted_install_compiles_a_module(tmp_path: Path):
    """The tester's case: the next start must repair the install, and the compile must work.

    A tool list is not enough: with the polars engine missing the server starts and lists every
    tool, and only `compile_module` fails.
    """
    root = _project_copy(tmp_path)
    inherited = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}
    env = {**inherited, "UV_LINK_MODE": "copy", "JMC_OFFLINE": "1",
           "JUST_DNA_PIPELINES_CACHE_DIR": str(tmp_path / "cache")}
    try:
        # The kill races polars' copy, which a warm page cache finishes within milliseconds of
        # its dist-info appearing (2026-12-25, on 0.14's dependency set: a fixed 50 ms delay never
        # caught it, an immediate kill about two runs in three). Cut a fresh install again until
        # one leaves the engine half written; the repair below is what is tested.
        damaged: list[str] = []
        for _attempt in range(6):
            shutil.rmtree(root / ".venv", ignore_errors=True)
            _cut_short(root, env)
            damaged = launch.incomplete_packages(root / ".venv")
            if "polars-runtime-32" in damaged:
                break
        assert "polars-runtime-32" in damaged, damaged  # the engine `compile_module` needs

        log = tmp_path / "server.err"
        server = json.loads(CODEX_MANIFEST.read_text())["mcpServers"]["just-module-creator"]
        proc = subprocess.Popen(
            [server["command"], *server["args"]], cwd=root / server["cwd"], env=env, text=True,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=log.open("w"),
        )
        try:
            init = _call(proc, log, 1, "initialize", {
                "protocolVersion": "2025-06-18", "capabilities": {},
                "clientInfo": {"name": "first-install-test", "version": "0"},
            })
            assert "result" in init, init
            assert proc.stdin
            proc.stdin.write('{"jsonrpc":"2.0","method":"notifications/initialized"}\n')
            answer = _call(proc, log, 2, "tools/call", {"name": "compile_module", "arguments": {
                "spec_dir": str(FTO_BMI), "output_dir": str(tmp_path / "out")}})
        finally:
            proc.kill()
            proc.wait()

        assert not answer["result"].get("isError"), answer["result"]["content"][0]["text"][:500]
        compiled = json.loads(answer["result"]["content"][0]["text"])
        assert compiled["success"] is True, compiled["errors"]
        assert launch.incomplete_packages(root / ".venv") == []
    finally:
        shutil.rmtree(root / ".venv", ignore_errors=True)  # ~700 MB, on a temp folder maybe in RAM
