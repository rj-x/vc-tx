#!/bin/zsh
# Installs (or re-installs) the daily calendar fetch as a launchd user
# agent on this machine (register 152). Runs scripts/calendar_daily.sh at
# 07:05 local every day; launchd runs a missed slot when the machine
# next wakes. Remove with:  scripts/install_calendar_schedule.sh --remove
set -euo pipefail
REPO="$(cd "$(dirname "$0")/.." && pwd)"
LABEL=local.vc-tx.calendar-daily
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
DOMAIN="gui/$(id -u)"

launchctl bootout "$DOMAIN/$LABEL" 2>/dev/null || true
if [ "${1:-}" = "--remove" ]; then
  rm -f "$PLIST"; echo "removed $LABEL"; exit 0
fi
mkdir -p "$HOME/Library/LaunchAgents" "$REPO/logs/calendar"
cat > "$PLIST" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key>
  <array><string>/bin/zsh</string><string>$REPO/scripts/calendar_daily.sh</string></array>
  <key>WorkingDirectory</key><string>$REPO</string>
  <key>StartCalendarInterval</key>
  <dict><key>Hour</key><integer>7</integer><key>Minute</key><integer>5</integer></dict>
  <key>StandardOutPath</key><string>$REPO/logs/calendar/launchd.out</string>
  <key>StandardErrorPath</key><string>$REPO/logs/calendar/launchd.err</string>
</dict>
</plist>
PL
launchctl bootstrap "$DOMAIN" "$PLIST"
launchctl print "$DOMAIN/$LABEL" | grep -E "state|path|program" | head -5
echo "installed $LABEL -> $PLIST (daily 07:05 local; log: logs/calendar/)"
