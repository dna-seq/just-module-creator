#!/usr/bin/env bash
# Run a long command so that nothing but its own end stops it, and wait for its verdict.
#
#   scripts/detached.sh run STEM CMD [ARGS...]    start CMD detached, then wait for it
#   scripts/detached.sh wait STEM                 wait for a run started before
#
# The one way to wait here (desk #1516): `scripts/suite.sh` and `scripts/release.sh` start through
# this, so either is run as a plain background command. The wait can be cut (a client's timeout, a
# cleared session) and the run goes on; `wait STEM` picks it up again.
#
# STEM.log takes the output, STEM.pid the process, STEM.exit the exit code once it ends. Both forms
# print the log's end and exit with the command's own code, or 99 when it died without leaving one:
# no verdict, never a pass.
set -u

# A process's start, in clock ticks since boot; a reused pid has another. Empty when it is gone.
started() { sed 's/.*) //' "/proc/$1/stat" 2>/dev/null | cut -d' ' -f20; }

wait_for() {
    local stem=$1 pid born
    if [ ! -f "$stem.exit" ] && [ ! -f "$stem.pid" ]; then
        echo "detached: no run at $stem" >&2
        exit 2
    fi
    read -r pid born <"$stem.pid"
    while [ ! -f "$stem.exit" ]; do
        if [ "$(started "$pid")" != "$born" ]; then
            sleep 1 # it may have ended between the two tests
            [ -f "$stem.exit" ] && break
            tail -n 25 "$stem.log"
            echo "NO VERDICT: process $pid is gone and left no exit code ($stem.log)" >&2
            exit 99
        fi
        sleep 1
    done
    tail -n 25 "$stem.log"
    exit "$(cat "$stem.exit")"
}

mode=${1:-}
stem=${2:-}
case "$mode:$stem" in
run:?*)
    shift 2
    [ $# -gt 0 ] || { echo "detached: no command given" >&2; exit 2; }
    if [ -e "$stem.pid" ]; then
        echo "detached: $stem was used by another run" >&2
        exit 2
    fi
    mkdir -p "$(dirname "$stem")"
    # The run names itself in STEM.pid only once setsid has taken it out of this group, so whoever
    # sees that file may lose this wait and keep the run (a pid written here lost 22 of 40).
    # The code is written beside and renamed, so a waiter never reads an empty file.
    setsid nohup bash -c '
        stem=$1; shift
        born=$(sed "s/.*) //" "/proc/$$/stat" | cut -d" " -f20)
        echo "$$ $born" >"$stem.pid.part"
        mv "$stem.pid.part" "$stem.pid"
        "$@"
        echo $? >"$stem.exit.part"
        mv "$stem.exit.part" "$stem.exit"
    ' detached "$stem" "$@" >"$stem.log" 2>&1 </dev/null &
    starter=$!
    while [ ! -f "$stem.pid" ]; do
        if ! kill -0 "$starter" 2>/dev/null && [ ! -f "$stem.pid" ]; then
            echo "detached: the run never started ($stem.log)" >&2
            exit 99
        fi
        sleep 0.05
    done
    echo "running detached, log $stem.log"
    echo "if this wait is cut, the run goes on; wait again with: $(dirname "$0")/detached.sh wait $stem"
    wait_for "$stem"
    ;;
wait:?*) wait_for "$stem" ;;
*)
    echo "usage: scripts/detached.sh run STEM CMD [ARGS...] | wait STEM" >&2
    exit 2
    ;;
esac
