#!/usr/bin/env bash
# Run the whole test suite the way this repository runs it, and say pass or fail from pytest's
# own exit code, never from a pipe's (desk #886: `pytest | tail` reports tail's code, and a pass
# was claimed over a failure twice).
#
#   scripts/suite.sh [pytest args...]
#
# nice 18 and 4 workers (the person's rule for this machine). The log and the exit code go to
# data/interim/suite_<UTC stamp>.log and .exit (git-ignored). Refuses to start while
# pyproject.toml's version differs from the installed package's: the manifest tests read the
# installed metadata, so a bump not yet synced fails them. A bump during the run is said at the end.
# Refuses too while the environment differs from uv.lock (`uv sync --check`): on 2026-12-24 a lock
# moved to enricher 0.13.1 by a merge ran the release's suite against 0.13.0 and failed two pins.
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root" || exit 2

declared() {
    uv run --no-sync python -c \
        'import tomllib; print(tomllib.load(open("pyproject.toml", "rb"))["project"]["version"])'
}
installed() {
    uv run --no-sync python -c \
        'from importlib.metadata import version; print(version("just-module-creator"))'
}

want=$(declared) || exit 2
have=$(installed) || exit 2
if [ "$want" != "$have" ]; then
    echo "refused: pyproject.toml says $want, the installed package is $have. Run uv sync first." >&2
    exit 2
fi
if ! uv sync --check -q >/dev/null 2>&1; then
    echo "refused: the environment differs from uv.lock (uv sync --check). Run uv sync first." >&2
    exit 2
fi

stamp=$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p data/interim
log="data/interim/suite_$stamp.log"
exit_file="data/interim/suite_$stamp.exit"
echo "suite: $want, log $root/$log"

nice -n 18 uv run --no-sync pytest -n 4 -q "$@" >"$log" 2>&1
rc=$?
echo "$rc" >"$exit_file"

tail -n 15 "$log"
after=$(declared)
if [ "$after" != "$want" ]; then
    echo "note: the version moved from $want to $after during the run; manifest failures may be that."
fi
if [ "$rc" -eq 0 ]; then
    echo "PASS: pytest exit 0 ($log)"
else
    echo "FAIL: pytest exit $rc ($log)"
fi
exit "$rc"
