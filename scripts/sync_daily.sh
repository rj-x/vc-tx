#!/bin/zsh
# Daily Finsa sync — run manually, ideally every trading day:
#     scripts/sync_daily.sh
# Steps: sync (all instruments incl. futures) -> status -> validate ->
#        rebuild clean store -> verify. Logs to logs/sync/YYYY-MM-DD.log.
# Rationale: the minute feed has a ~30-day rolling retention floor —
# unsynced 1M data is permanently lost. See DATA.md.
set -uo pipefail
cd "$(dirname "$0")/.."
export PYTHONUNBUFFERED=1   # stream python output live through the tee pipe

LOGDIR=logs/sync
mkdir -p "$LOGDIR"
LOG="$LOGDIR/$(date +%F).log"

echo "sync starting — full run takes several minutes; streaming to terminal"
echo "and appending to $LOG"

{
  echo "=== sync start $(date -u +%FT%TZ) ==="

  # 1. pull new bars into data/ (all instruments — incl. uk100fut/uk100sep26 —
  #    all feeds, all sides)
  #    Programme Plan D0 (register 158): the sync exits 2 when the feed's
  #    response shape has changed (D0.3 — halted, nothing merged) and 1
  #    when a cash session is short of its minutes with no recorded cause
  #    (D0.1 — the completeness pin prints at the end of every sync).
  #    D0.4 (register 160): it exits 3 when any feed's fetch failed —
  #    nothing from that feed merged; re-run the sync.
  venv/bin/python scripts/collect.py sync --instr all
  SYNC_RC=$?

  # 2. check what landed (validate exits 1 on NEW issues beyond the
  #    accepted baseline in data/_known_issues.json)
  venv/bin/python scripts/collect.py status
  venv/bin/python scripts/collect.py validate
  VALIDATE_RC=$?

  # 3. rebuild the clean store from raw
  venv/bin/python scripts/store.py build --instr all
  BUILD_RC=$?
  venv/bin/python scripts/store.py verify --instr all
  VERIFY_RC=$?
  # register 141 (register 104 part 3 amended): fetch this week's
  # calendar, AUTO-MERGE High USD/GBP rows into the live file (dated
  # merge log), then gate — fails only on unmerged High USD/GBP rows or
  # a current week the fetcher never captured; warns on past week holes
  venv/bin/python scripts/macro_fetch.py || echo "!! macro fetch failed (see above) — the gate below decides"
  venv/bin/python scripts/macro_fetch.py --gate
  GATE_RC=$?
  if [ $GATE_RC -ne 0 ]; then VERIFY_RC=$GATE_RC; fi

  echo "=== done $(date -u +%FT%TZ) sync=$SYNC_RC validate=$VALIDATE_RC build=$BUILD_RC verify=$VERIFY_RC ==="
  if [ $SYNC_RC -ne 0 ] || [ $VALIDATE_RC -ne 0 ] || [ $BUILD_RC -ne 0 ] || [ $VERIFY_RC -ne 0 ]; then
    echo "!!! FAILURE — see above"
  fi
} 2>&1 | tee -a "$LOG"

# keep 60 days of logs
find "$LOGDIR" -name '*.log' -mtime +60 -delete
