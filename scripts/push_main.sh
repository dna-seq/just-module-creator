#!/usr/bin/env bash
# Push a tested release commit to origin's main; when a peer pushed first, merge, test, go on.
#
#   sha=$(scripts/push_main.sh VERSION TESTED_SHA)
#
# Until 2026-12-29 the release stopped at a refused push and steps 5 to 8 were done by hand, five
# releases in three days (desk #1516). The other seats push notes and findings all day, so what a
# merge owes is what differs between the tested tree and the merged one: `scripts/tests_for.py`
# answers with nothing, the few test files that read documents, or the whole suite, which also earns
# a new rehearsal.
#
# Other sessions share this working tree, so it pushes the commit it tested and never "whatever main
# is now", and it starts no merge while another is in progress. Never forced. Exit 0 with the pushed
# commit on stdout (everything else goes to stderr); 1 when main is not on origin, the reason
# printed, and main may then hold the merge, unpushed.
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root" || exit 1
usage="usage: scripts/push_main.sh VERSION TESTED_SHA"
version=${1:?$usage}
tested=${2:?$usage}

refuse() {
    echo "push_main: $1" >&2
    exit 1
}
say() { echo "   $1" >&2; }

for attempt in 1 2 3 4; do
    if git push -q origin "$tested:refs/heads/main"; then
        echo "$tested"
        exit 0
    fi
    [ "$attempt" -lt 4 ] || refuse "a peer pushed before each of $attempt tries"
    git fetch -q origin || refuse "git fetch failed"
    [ "$(git rev-list --count "$tested..origin/main")" -gt 0 ] ||
        refuse "origin refused main, and not because a peer pushed first"
    if git rev-parse -q --verify MERGE_HEAD >/dev/null; then
        refuse "another session has a merge in progress in this tree; left as it is"
    fi
    [ "$(git rev-parse --abbrev-ref HEAD)" = main ] || refuse "the tree is no longer on main"
    say "a peer pushed first; merging:"
    git log --format='     %h %s' "$tested..origin/main" >&2
    if ! git merge -q -m "Merge origin/main into the release of $version

Seat: just-module-creator/lead
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>" origin/main >&2; then
        # None was in progress above, so a MERGE_HEAD here is this merge's own.
        git rev-parse -q --verify MERGE_HEAD >/dev/null && git merge --abort
        refuse "origin/main does not merge here (git's reason is above)"
    fi
    merged=$(git rev-parse HEAD)
    for f in pyproject.toml .claude-plugin/plugin.json .codex-plugin/plugin.json; do
        git show "$merged:$f" | grep -q "\"$version\"" ||
            refuse "$f no longer says $version after the merge"
    done
    # Tree against tree: also what another session committed on main here since the tested commit.
    # No renames: a moved file's old path is a change too.
    owed=$(git -c core.quotePath=false diff --no-renames --name-only "$tested" "$merged" |
        uv run --no-sync python scripts/tests_for.py) ||
        refuse "could not tell which tests the merge owes"
    case "$owed" in
    none) say "no test reads what came in" ;;
    all)
        say "the merge owes the whole suite and a new rehearsal"
        uv sync -q >&2 || refuse "uv sync failed after the merge"
        scripts/suite.sh --inline -n 8 >&2 || refuse "the suite failed on the merge"
        uv run --no-sync python scripts/release_check.py >&2 ||
            refuse "the polygon rehearsal did not pass on the merge"
        ;;
    *)
        say "the merge owes: $owed"
        # shellcheck disable=SC2086  # a list of test files, split on purpose
        nice -n 18 uv run --no-sync pytest -q -n 4 $owed >&2 ||
            refuse "failed on the merge: pytest $owed"
        ;;
    esac
    tested=$merged
done
