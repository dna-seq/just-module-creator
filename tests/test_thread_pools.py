"""The suite's parallel workers share the physical cores (the person's rule, 2026-12-25)."""

import os

import polars as pl
import pytest
from conftest import THREAD_POOL_VARS, physical_cores, thread_share


def test_physical_cores_is_at_most_the_logical_count() -> None:
    assert 1 <= physical_cores() <= (os.cpu_count() or 1)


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
