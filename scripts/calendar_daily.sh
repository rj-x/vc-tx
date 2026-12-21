#!/bin/zsh
# Daily macro-calendar fetch-and-merge, unattended (register 152; operator
# ruling 2026-12-21 2d). The feed serves the CURRENT week only, so a week
# nobody fetches is a permanent hole (2026-11-08 and 2026-11-29). This
# runs the fetch + automatic merge every day without the operator; the
# GATE stays in the operator's sync (scripts/sync_daily.sh) and is not
# run here. Installed by scripts/install_calendar_schedule.sh (launchd).
# Logs to logs/calendar/YYYY-MM-DD.log, 60 days kept.
set -uo pipefail
cd "$(dirname "$0")/.."
export PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

LOGDIR=logs/calendar
mkdir -p "$LOGDIR"
LOG="$LOGDIR/$(date +%F).log"
{
  echo "=== calendar fetch start $(date -u +%FT%TZ) ==="
  venv/bin/python scripts/macro_fetch.py > "$LOGDIR/.last_run.txt" 2>&1
  RC=$?
  # the fetcher prints every staged row; keep the head and the outcome
  grep -E "^(fetched|WARN|FETCH FAILED|REFUSING|captured|Staging:|AUTO-MERGE|auto-merge|Traceback|[A-Za-z]*Error)" "$LOGDIR/.last_run.txt"
  echo "=== calendar fetch done $(date -u +%FT%TZ) rc=$RC ==="
  if [ $RC -ne 0 ]; then echo "!!! FAILURE — full output in $LOGDIR/.last_run.txt"; fi
} >> "$LOG" 2>&1
find "$LOGDIR" -name '*.log' -mtime +60 -delete
