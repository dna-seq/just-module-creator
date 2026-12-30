"""`registry_download` writes only where nothing is lost or mixed in (F348).

Production's `just-dna-seq/bodybuilding` withdrew `pgs.csv` after 2.0.3; downloading 2.0.3 and then
2.0.10 into one folder left it there, and a compile shipped the withdrawn scores
(`assets/logo_served_bytes`, section 2). The two versions here are the HFE example and the same with
a table fewer; the client's network half is the only stand-in, and it writes as the real one does.
"""

from __future__ import annotations

import shutil
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest
from conftest import REFERENCE_EXAMPLES
from just_dna_registry import RegistryError

from just_module_creator.settings import Settings
from just_module_creator.tools import advanced
from just_module_creator.tools.comparison import scratch_root

HFE = REFERENCE_EXAMPLES / "hfe_hemochromatosis"
WITHDRAWN = "studies.csv"


@pytest.fixture
def download(make_client, monkeypatch, tmp_path: Path):
    class _Client:
        def download(self, namespace, name, version, dest, *, include_inputs):
            if version == "9.9.9":
                dest.mkdir(parents=True, exist_ok=True)
                (dest / "variants.csv").write_text("half a download")
                raise RegistryError(503, "maintenance")
            shutil.copytree(HFE, dest, dirs_exist_ok=True)
            (dest / "logs").mkdir(exist_ok=True)
            (dest / "logs" / "authoring.log").write_text(f"{version}\n")
            if version == "2.0.0":
                (dest / WITHDRAWN).unlink()
            identity = SimpleNamespace(canonical_id=f"{namespace}/{name}@{version}")
            return SimpleNamespace(identity=identity)

    monkeypatch.setattr(advanced, "client_for", lambda *a, **kw: _Client())
    settings = Settings(
        offline=False,
        _env_file=None,  # type: ignore[call-arg]
        workspace=str(tmp_path),
    )

    async def _call(version: str, dest: Path) -> Any:
        args = {
            "target": "prod",
            "namespace": "just-dna-seq",
            "name": "hfe_hemochromatosis",
            "version": version,
            "dest": str(dest),
        }
        async with make_client(settings=settings) as client:
            result = (await client.call_tool("registry_download", args)).data
        scratch = scratch_root(settings)
        assert not list(scratch.glob("*")), "the scratch copy stayed"
        return result

    return _call


def _tree(root: Path) -> dict[str, bytes]:
    return {p.relative_to(root).as_posix(): p.read_bytes() for p in root.rglob("*") if p.is_file()}


async def test_a_second_version_does_not_mix_with_the_first(download, tmp_path: Path) -> None:
    work = tmp_path / "work"
    first = await download("1.0.0", work)
    assert first.success, first.message
    before = _tree(work)
    assert WITHDRAWN in before and "logs/authoring.log" in before
    second = await download("2.0.0", work)
    assert second.success is False
    assert second.data["not_in_this_download"] == [WITHDRAWN]
    assert second.data["would_overwrite"] == ["logs/authoring.log"]
    assert f"`{WITHDRAWN}`" in second.message and "Nothing was written" in second.message
    assert _tree(work) == before
    clean = await download("2.0.0", tmp_path / "work2")
    assert clean.success and WITHDRAWN not in _tree(tmp_path / "work2")


async def test_an_edit_is_never_overwritten(download, tmp_path: Path) -> None:
    work = tmp_path / "work"
    await download("1.0.0", work)
    readme = work / "README.md"
    readme.write_text(readme.read_text() + "\nMy own line.\n")
    again = await download("1.0.0", work)
    assert again.success is False and again.data["would_overwrite"] == ["README.md"]
    assert again.data["not_in_this_download"] == []
    assert readme.read_text().endswith("My own line.\n")


async def test_a_repeat_and_a_hidden_file_are_harmless(download, tmp_path: Path) -> None:
    work = tmp_path / "work"
    (work / ".git").mkdir(parents=True)
    (work / ".git" / "HEAD").write_text("ref: refs/heads/main\n")
    assert (await download("1.0.0", work)).success
    (work / "variants.csv").unlink()
    assert (await download("1.0.0", work)).success, "a missing file is filled in, nothing is lost"
    assert (work / "variants.csv").read_bytes() == (HFE / "variants.csv").read_bytes()
    assert (work / ".git" / "HEAD").is_file()


async def test_a_failed_download_leaves_nothing_behind(download, tmp_path: Path) -> None:
    result = await download("9.9.9", tmp_path / "work")
    assert result.success is False and "maintenance" in result.message
    assert not (tmp_path / "work").exists()


async def test_the_download_is_staged_in_the_scratch_folder(download, tmp_path: Path) -> None:
    await download("1.0.0", tmp_path / "work")
    assert (tmp_path / ".jmc-scratch").is_dir(), "the emptiness check above has a subject"
    assert (tmp_path / "work").stat().st_mode & 0o777 == (
        tmp_path / ".jmc-scratch"
    ).stat().st_mode & 0o777


async def test_a_linked_folder_is_not_written_through(download, tmp_path: Path) -> None:
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "authoring.log").write_text("another module's\n")
    work = tmp_path / "work"
    work.mkdir()
    (work / "logs").symlink_to(outside, target_is_directory=True)
    result = await download("1.0.0", work)
    assert result.success is False and "logs" in result.data["not_in_this_download"]
    assert (outside / "authoring.log").read_text() == "another module's\n"
    assert [p.name for p in work.iterdir()] == ["logs"]


async def test_a_hidden_log_counts_and_a_folder_is_not_a_file(download, tmp_path: Path) -> None:
    work = tmp_path / "work"
    await download("1.0.0", work)
    (work / "logs" / ".old.log").write_text("another version's\n")
    hidden = await download("1.0.0", work)
    assert hidden.success is False and hidden.data["not_in_this_download"] == ["logs/.old.log"]
    odd = tmp_path / "odd"
    (odd / "variants.csv").mkdir(parents=True)
    folder = await download("1.0.0", odd)
    assert folder.success is False and folder.data["would_overwrite"] == ["variants.csv"]


async def test_a_copy_that_fails_half_way_can_be_repeated(
    download, monkeypatch, tmp_path: Path
) -> None:
    work, real, calls = tmp_path / "work", shutil.copyfile, []

    def _full_disk(src, dst, **kw):
        if Path(dst).parent == work and (calls.append(dst) or len(calls) == 3):
            Path(dst).write_text("cut sh")
            raise OSError(28, "No space left on device")
        return real(src, dst, **kw)

    with monkeypatch.context() as patch:
        patch.setattr(advanced.shutil, "copyfile", _full_disk)
        failed = await download("1.0.0", work)
    assert failed.success is False and "No space left" in failed.message
    assert len(_tree(work)) == 2, "whole files only, no cut one"
    assert (await download("1.0.0", work)).success
    assert _tree(work)["variants.csv"] == (HFE / "variants.csv").read_bytes()
    (work / "variants.csv").chmod(0o444)
    assert (await download("1.0.0", work)).success, "an identical read-only file is left alone"
