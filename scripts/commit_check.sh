#!/bin/sh
# Read before committing: ruff on the paths, and what each path changes (desk #810).
#
#   scripts/commit_check.sh src/just_module_creator/dryrun.py docs/CHANGELOG.md
#
# A commit chain once ran past a ruff error (2026-12-12), and a docs move was pushed without
# its stat read (9a5ce09 took eleven open findings with it). This prints each path's change
# against HEAD (staged and not), marks a file losing more than 100 lines, and runs ruff on the
# Python files named.
#
# Refuses (exit 1) on a ruff error, a path that does not exist and is not deleted in git, or
# a directory: a directory is not an explicit path (CLAUDE.md §11, `git add -u <dir>` swept a
# concurrent session's edits). Exit 0 otherwise; reading the stat is still the reader's job.
set -u
cd "$(dirname "$0")/.." || exit 2
[ $# -gt 0 ] || { echo "usage: scripts/commit_check.sh PATH..." >&2; exit 2; }

refuse=0
py=""
for p in "$@"; do
  if [ -d "$p" ]; then
    echo "commit_check: $p is a directory; name the files" >&2
    refuse=1
  elif [ -e "$p" ]; then
    case "$p" in *.py) py="$py $p" ;; esac
  elif ! git ls-files --error-unmatch -- "$p" >/dev/null 2>&1; then
    echo "commit_check: $p does not exist and git does not track it" >&2
    refuse=1
  fi
done

echo "— what each path changes against HEAD —"
for p in "$@"; do
  [ -d "$p" ] && continue
  if git ls-files --error-unmatch -- "$p" >/dev/null 2>&1; then
    line=$(git diff --numstat HEAD -- "$p")
    if [ -z "$line" ]; then
      echo "  unchanged  $p"
      continue
    fi
    # numstat: added, deleted, path ("-" for a binary file).
    set -- $line
    mark=""
    [ "$2" != "-" ] && [ "$2" -gt 100 ] && mark="  <- loses $2 lines: read it"
    echo "  +$1 -$2  $p$mark"
  elif [ -e "$p" ]; then
    echo "  new ($(wc -l < "$p") lines)  $p"
  fi
done

if [ -n "$py" ]; then
  echo "— ruff —"
  # shellcheck disable=SC2086  # the list is space-separated paths named on the command line
  uv run ruff check $py || refuse=1
fi
[ $refuse -eq 0 ] || echo "commit_check: refused" >&2
exit $refuse
