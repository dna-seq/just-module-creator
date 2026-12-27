"""The suite's parallel workers share the physical cores (the person's rule, 2026-12-25)."""

import os
from pathlib import Path

import polars as pl
import pytest
from conftest import THREAD_POOL_VARS, physical_cores, thread_share


def test_physical_cores_is_at_most_the_logical_count() -> None:
    assert 1 <= physical_cores() <= (os.cpu_count() or 1)


def test_physical_cores_counts_only_the_cpus_this_process_may_use(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Two cores with two threads each, laid out the way Linux numbers them: core 0 is CPUs 0 and 2.
    cpuinfo = "".join(
        f"processor\t: {cpu}\nphysical id\t: 0\ncore id\t\t: {cpu % 2}\n\n" for cpu in range(4)
    )
    real_read_text = Path.read_text

    def read_text(self: Path, *args: object, **kwargs: object) -> str:
        if str(self) == "/proc/cpuinfo":
            return cpuinfo
        return real_read_text(self, *args, **kwargs)  # type: ignore[arg-type]

    monkeypatch.setattr(Path, "read_text", read_text)
    monkeypatch.setattr(os, "sched_getaffinity", lambda pid: {0, 1, 2, 3})
    assert physical_cores() == 2
    # Pinned to core 0's two threads, the process has one core, not the machine's two.
    monkeypatch.setattr(os, "sched_getaffinity", lambda pid: {0, 2})
    assert physical_cores() == 1


@pytest.mark.skipif(
    "PYTEST_XDIST_WORKER_COUNT" not in os.environ, reason="only an xdist worker has a share"
)
def test_a_parallel_worker_sizes_its_pools_to_its_share_of_the_physical_cores() -> None:
    workers = int(os.environ["PYTEST_XDIST_WORKER_COUNT"])
    share = thread_share(workers)
    assert share == max(1, physical_cores() // workers // 2)
    for var in THREAD_POOL_VARS:
        assert os.environ.get(var) == str(share), var
    # The variable reached polars before its pool was built, not merely the environment.
    assert pl.thread_pool_size() == share
