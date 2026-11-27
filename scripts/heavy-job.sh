#!/bin/bash
# Only ONE HEAVY job at a time on the shared machine (tsc, next build, full vitest).
#
# Why: on 2026-09-28 the mini (16 GB) ran out of memory twice in
# 30 minutes. Cause measured in the command log: three sessions in
# parallel each launched a `tsc --noEmit` of a big project with
# --max-old-space-size=8192, plus vitest runs, in the same minute. Force Quit
# showed 38 GB for the launcher, which counts everything it started.
#
# Usage (env variables pass through):
#   NODE_OPTIONS=--max-old-space-size=8192 bash "$HOME/.claude/scripts/heavy-job.sh" npx tsc --noEmit -p tsconfig.json
#   bash "$HOME/.claude/scripts/heavy-job.sh" bash -c 'cd X && npx vitest run'
#
# The others wait for their turn (30 min max, then exit code 75). The lock lives
# in /tmp/claude-<uid>, shared by all sessions and all accounts.

LOCK="/tmp/claude-$(id -u)/heavy-job.lock"
WAIT="${HEAVY_JOB_WAIT:-1800}"
mkdir -p "$(dirname "$LOCK")"

if [ "$#" -eq 0 ]; then
  echo "usage: heavy-job.sh <command...>" >&2
  exit 64
fi

# Try without waiting, so we can say we are waiting when that is the case.
if /usr/bin/lockf -k -t 0 "$LOCK" true 2>/dev/null; then
  :
else
  echo "[heavy-job] another heavy job is running, waiting for my turn (max ${WAIT}s)..." >&2
fi
exec /usr/bin/lockf -k -t "$WAIT" "$LOCK" "$@"
