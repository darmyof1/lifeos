#!/usr/bin/env bash
# bus-step1-rollback.sh - undoes ONLY what bus-step1-install.sh did (handover 56): the manifest in the newest backup folder (or the folder given) lists the rule lines it
# added, removed and edited and the config entries and tools it added. Those are undone one by one; everything changed since (a later rule, another config key,
# another tool) stays. If something the install wrote was changed afterwards, it stops BEFORE writing anything and says which file. It also removes the plugin folder
# (or puts the old one back) and renames the bus store to bus.sqlite.rolled-back-<time> (events are kept, nothing is deleted).
# Usage: bash deploy/loop8/bus-step1/bus-step1-rollback.sh [--dry-run] [backup-folder]    The gateway must be stopped for a real run.
set -euo pipefail
DRY=0; T=""
for a in "$@"; do case "$a" in --dry-run) DRY=1 ;; *) T="$a" ;; esac; done
HERE="$(cd "$(dirname "$0")" && pwd)"
STATE="${LOOP1_STATE:-$HOME/loop1/state}"; W="${LOOP1_WORKSPACES:-$HOME/loop1/workspaces}"; BUS="${LOOP1_BUS_DIR:-$HOME/loop1/bus}"; BK="${LOOP1_BACKUPS:-$HOME/loop1/backups/bus-step1}"
[ -n "$T" ] || { [ -f "$BK/LAST" ] && T="$(cat "$BK/LAST")"; }
[ -n "$T" ] && [ -f "$T/manifest.json" ] || { echo "no backup folder with a manifest found. Stop."; exit 1; }
if [ "$DRY" = 1 ]; then echo "DRY RUN. Would undo the changes listed in $T/manifest.json (rules and config), remove $STATE/extensions/event-bus (or restore the old one), rename $BUS/bus.sqlite. Nothing written."; exit 0; fi
if [ "${BUS_INSTALL_SCRATCH:-0}" = 1 ] && [ "$STATE" != "$HOME/loop1/state" ]; then :; else
  pgrep -f "openclaw.*gateway run" >/dev/null && { echo "Gateway is running. Stop it first. Stop."; exit 1; }
fi
python3 "$HERE/step1.py" rollback "$W" "$STATE/openclaw.json" "$T/manifest.json" || exit 1
rm -rf "$STATE/extensions/event-bus"
[ -d "$T/event-bus-ext" ] && cp -a "$T/event-bus-ext" "$STATE/extensions/event-bus" || true
[ -f "$BUS/bus.sqlite" ] && mv "$BUS/bus.sqlite" "$BUS/bus.sqlite.rolled-back-$(date +%Y%m%d-%H%M%S)" || true
for a in coo cho cfo clo; do
  if [ -d "$W/$a/.git" ]; then git -C "$W/$a" add AGENTS.md; git -C "$W/$a" -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 bus step 1 rolled back" -- AGENTS.md || true; fi
done
echo "Rolled back from $T. Start the gateway again and run the health check."
