#!/usr/bin/env bash
# Cut a release of this plugin, in the order the lead keeps it, stopping at the first failed step
# (desk #885: on 2026-12-16 a peer pushed between hand-run steps; on 2026-12-19 the tag reached
# origin before main did).
#
#   scripts/release.sh VERSION ["what it carries"]      e.g. scripts/release.sh 0.48.45 "F290, RM155"
#
# Run it as a plain background command: it goes on when the wait for it is cut, and the line printed
# first says how to wait again (scripts/detached.sh; `--inline` as the first argument runs it in
# this process).
#
#   1 preflight   on main, fast-forwarded to origin; the version files, uv.lock and the changelog
#                 unchanged in the tree; tag vVERSION free here and on origin; [Unreleased] not empty;
#                 a summary that says adopted or adoption needs the ledger of each minor it names
#                 whole, and every ledger when it names none (D4)
#   2 suite       scripts/suite.sh on 8 workers, before the bump (a bump mid-run fails the manifest tests)
#   3 bump        pyproject.toml and both manifests, uv lock, uv sync, the changelog's
#                 [Unreleased] entries under "## [VERSION] — date"; one commit of those five files
#   4 rehearsal   scripts/release_check.py, a registry_check on the polygon (one dry run)
#   5 push main   never forced; when a peer pushed first, scripts/push_main.sh merges, runs what the
#                 incoming files owe and pushes again
#   6 tag         vVERSION, pushed only after main
#   6b release    the branch `release` fast-forwarded to the tag: what Codex users install (D8)
#   7 reinstall   scripts/reinstall_plugin.py, retried while GitHub lacks the push
#   8 compile     scripts/installed_compile.py, fto_bmi strict through the installed copy
#
# It pushes and tags under the lead's grant; it never publishes to a package index or to the
# registry's production instance. The announcement stays the seat's: it says what changed.
set -u
root=$(cd "$(dirname "$0")/.." && pwd)
cd "$root" || exit 2

if [ "${1:-}" = --inline ]; then
    shift
elif printf '%s' "${1:-}" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'; then
    stem="data/interim/release_$1_$(date -u +%Y%m%dT%H%M%SZ)"
    exec scripts/detached.sh run "$stem" scripts/release.sh --inline "$@"
fi

version=${1:-}
summary=${2:-}
if ! printf '%s' "$version" | grep -Eq '^[0-9]+\.[0-9]+\.[0-9]+$'; then
    echo "usage: scripts/release.sh X.Y.Z [\"what it carries\"]" >&2
    exit 2
fi
tag="v$version"
files=(pyproject.toml .claude-plugin/plugin.json .codex-plugin/plugin.json uv.lock docs/CHANGELOG.md)
done_steps=()

step() { echo "== step $1/8 $2"; }
ok() { done_steps+=("$1"); echo "   ok: $1"; }
stop() {
    echo "STOPPED: $1" >&2
    if [ ${#done_steps[@]} -gt 0 ]; then
        printf '   done: %s\n' "${done_steps[@]}" >&2
    else
        echo "   done: nothing" >&2
    fi
    [ -n "${2:-}" ] && echo "   left: $2" >&2
    exit 1
}

step 1 preflight
[ "$(git rev-parse --abbrev-ref HEAD)" = main ] || stop "not on main"
git fetch -q origin || stop "git fetch failed"
git merge -q --ff-only origin/main || stop "main and origin/main have diverged; merge them first"
git diff --quiet HEAD -- "${files[@]}" || stop "uncommitted changes in ${files[*]}; another seat's?"
git rev-parse -q --verify "refs/tags/$tag" >/dev/null && stop "tag $tag exists here"
[ -z "$(git ls-remote --tags origin "refs/tags/$tag")" ] || stop "tag $tag exists on origin"
current=$(grep -m1 -E '^version = ' pyproject.toml | sed -E 's/version = "(.*)"/\1/')
[ "$current" != "$version" ] || stop "pyproject.toml is already at $version"
entries=$(awk '/^## \[Unreleased\]/{f=1;next} /^## \[/{f=0} f && /^- /' docs/CHANGELOG.md | wc -l)
[ "$entries" -gt 0 ] || stop "docs/CHANGELOG.md has nothing under [Unreleased]"
if printf '%s' "$summary" | grep -Eiqw 'adopted|adoption'; then
    uv run --no-sync python scripts/integration_ledger.py --claim "$summary" ||
        stop "the summary says adopted, and a ledger it rests on is not whole (above)" \
            "account for the rows, or say in the summary what is still owed without the word"
fi
ok "preflight ($current -> $version, $entries changelog entries, main at $(git rev-parse --short HEAD))"

step 2 suite
tested=$(git rev-parse HEAD)
scripts/suite.sh --inline -n 8 || stop "the suite failed" "fix forward, then run this again"
ok "suite"

step 3 bump
# Another session may have committed on main while the suite ran.
owed=$(git -c core.quotePath=false diff --no-renames --name-only "$tested" HEAD |
    uv run --no-sync python scripts/tests_for.py) || stop "could not tell what moved during the suite"
case "$owed" in
none) ;;
all) stop "main moved during the suite in files it reads: $(git log --format=%h "$tested..HEAD" | tr '\n' ' ')" "run this again" ;;
*)
    # shellcheck disable=SC2086  # a list of test files, split on purpose
    nice -n 18 uv run --no-sync pytest -q -n 4 $owed || stop "failed after main moved: pytest $owed"
    ;;
esac
sed -i -E "s/^version = \"$current\"$/version = \"$version\"/" pyproject.toml
for m in .claude-plugin/plugin.json .codex-plugin/plugin.json; do
    sed -i -E "s/\"version\": \"$current\"/\"version\": \"$version\"/" "$m"
done
for f in pyproject.toml .claude-plugin/plugin.json .codex-plugin/plugin.json; do
    grep -q "$version" "$f" || stop "the version in $f did not move" "git checkout -- ${files[*]}"
done
today=$(date +%Y-%m-%d)
sed -i "0,/^## \[Unreleased\]$/s//## [Unreleased]\n\n## [$version] — $today/" docs/CHANGELOG.md
uv lock -q || stop "uv lock failed" "git checkout -- ${files[*]}"
uv sync -q || stop "uv sync failed" "git checkout -- ${files[*]}"
installed=$(uv run --no-sync python -c 'from importlib.metadata import version; print(version("just-module-creator"))')
[ "$installed" = "$version" ] || stop "installed $installed after uv sync" "git checkout -- ${files[*]}"
message="Release $version${summary:+: $summary}

Seat: just-module-creator/lead
Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>"
git commit -q --only -m "$message" -- "${files[@]}" || stop "the bump commit failed" "git checkout -- ${files[*]}"
release=$(git rev-parse HEAD)
ok "bump $(git rev-parse --short "$release")"

step 4 rehearsal
uv run --no-sync python scripts/release_check.py \
    || stop "the polygon rehearsal did not pass (nothing pushed)" "fix forward, or rerun from step 4 by hand"
ok "polygon rehearsal"

step 5 push main
release=$(scripts/push_main.sh "$version" "$release") || stop "main is not on origin (the reason is above)" \
    "git fetch; git merge origin/main; scripts/suite.sh; git push origin main; git tag $tag; git push origin $tag; git push origin $tag^{commit}:refs/heads/release; scripts/reinstall_plugin.py; scripts/installed_compile.py --version $version"
ok "main pushed"

step 6 tag
git tag "$tag" "$release" || stop "git tag failed" "git tag $tag $release; git push origin $tag; then steps 6b, 7 and 8"
git push -q origin "$tag" || stop "origin refused $tag" "git push origin $tag; then steps 6b, 7 and 8"
ok "$tag pushed"

step 6b release branch
# D8 (desk #838): Codex users install from `release`, so it moves only here, never forced.
git push -q origin "$tag^{commit}:refs/heads/release" \
    || stop "origin refused the release branch (not a fast-forward?)" "git push origin $tag^{commit}:refs/heads/release; then steps 7 and 8"
ok "release branch at $tag"

step 7 reinstall
for attempt in 1 2 3 4; do
    uv run --no-sync python scripts/reinstall_plugin.py
    rc=$?
    [ $rc -eq 0 ] && break
    [ $rc -eq 3 ] || stop "reinstall failed (exit $rc)" "scripts/reinstall_plugin.py; scripts/installed_compile.py --version $version"
    echo "   GitHub has not served $version yet; retry in 60 s ($attempt/4)"
    sleep 60
done
[ $rc -eq 0 ] || stop "the install is still not $version" "scripts/reinstall_plugin.py later; then scripts/installed_compile.py --version $version"
ok "reinstalled at $version"

step 8 compile
uv run --no-sync python scripts/installed_compile.py --version "$version" \
    || stop "fto_bmi did not compile through the installed copy" "read the output above; a fix is the next release"
ok "fto_bmi compiled strict through the installed copy"

echo "RELEASED $version: ${done_steps[*]}"
echo "left for the seat: announce it in the repository's channel, notes and state."
