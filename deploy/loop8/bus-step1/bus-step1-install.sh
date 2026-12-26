#!/usr/bin/env bash
# bus-step1-install.sh - bus step 1 (APR-0158, handovers 55 and 56): PURCHASES ONLY. The CEO approves the live run.
# What it does (in this order, after every check passes):
#   1. backs up openclaw.json, the four AGENTS.md (COO, CHO, CFO, CLO), the old plugin folder (if any) and the bus folder (if any) to a new backup folder;
#   2. installs the plugin folder <state>/extensions/event-bus (3 files + src/ + the node_modules/openclaw link, as the other plugins);
#   3. config: plugins.entries.event-bus = enabled with config (store path, workspaces, types = purchase.recorded only, notice file, wake limit);
#      adds the three bus tools to tools.alsoAllow of coo, cho, cfo, clo (sessions_send and every other tool stay as they are);
#   4. rules: removes the old "Purchases (P-57 ...)" rule from coo, cho, cfo, clo and adds ONE "Purchases on the bus (instruction set bus-1)" rule to each;
#      takes the two sentences about PURCHASE messages out of the COO's Send call (P-62) rule (the rest of that rule stays); stops when any other rule of the five
#      agent files still speaks of PURCHASE messages (it names the rule). CoS is not touched. A manifest of exactly what was added, removed and edited is saved
#      next to the backup; the rollback undoes only that. Lines are edited in place (live files hold channel IDs). Commits AGENTS.md per workspace like the other loop8 scripts.
# The bus store is <bus dir>/bus.sqlite (new, empty). Calendar, budget, records and questions stay the old way: the plugin refuses other types.
# Usage: bash deploy/loop8/bus-step1/bus-step1-install.sh [--dry-run]     The gateway must be stopped for a real run. Safe twice ("already").
# Paths (defaults are the live ones; the handover-55 scratch test sets all four):
#   LOOP1_STATE=~/loop1/state  LOOP1_WORKSPACES=~/loop1/workspaces  LOOP1_BUS_DIR=~/loop1/bus  LOOP1_BACKUPS=~/loop1/backups/bus-step1
# BUS_INSTALL_SCRATCH=1 skips the gateway-stopped check ONLY when LOOP1_STATE is not the live state folder.
set -euo pipefail
DRY=0
for a in "$@"; do case "$a" in --dry-run) DRY=1 ;; *) echo "Usage: $0 [--dry-run]"; exit 2 ;; esac; done
HERE="$(cd "$(dirname "$0")" && pwd)"; REPO="$(cd "$HERE/../../.." && pwd)"
STATE="${LOOP1_STATE:-$HOME/loop1/state}"; W="${LOOP1_WORKSPACES:-$HOME/loop1/workspaces}"; BUS="${LOOP1_BUS_DIR:-$HOME/loop1/bus}"
BK="${LOOP1_BACKUPS:-$HOME/loop1/backups/bus-step1}"; PLUG="$REPO/deploy/loop8/bus-plugin"; EXT="$STATE/extensions/event-bus"; CFG="$STATE/openclaw.json"
[ -f "$CFG" ] || { echo "config missing: $CFG. Stop."; exit 1; }
for f in index.js openclaw.plugin.json package.json src/bus.js src/store.js src/validate.js; do [ -f "$PLUG/$f" ] || { echo "plugin file missing in the repo: $f. Stop."; exit 1; }; done
python3 "$HERE/step1.py" check "$W" "$CFG" || exit 1
ALREADY="$(python3 "$HERE/step1.py" already "$W" "$CFG")"
if [ "$ALREADY" = yes ]; then echo "already installed (plugin entry and bus rules present). Nothing changed."; exit 0; fi
if [ "$DRY" = 1 ]; then
  echo "DRY RUN. Would back up to: $BK/<time>/ : openclaw.json, coo/cho/cfo/clo AGENTS.md, $EXT (if present), $BUS (if present)"
  echo "Would install plugin to: $EXT (index.js, openclaw.plugin.json, package.json, src/*, node_modules/openclaw link)"
  echo "Would set config: plugins.entries.event-bus {enabled, config {dbPath=$BUS/bus.sqlite, workspaces=$W, types=[purchase.recorded], notifyFile=$BUS/notices.jsonl, wakeMs=120000}}; add bus_publish bus_read bus_finish to alsoAllow of coo cho cfo clo"
  echo "Would remove the old Purchases (P-57) rule from coo cho cfo clo, add one 'Purchases on the bus (instruction set bus-1)' rule each, and take the PURCHASE-message sentences out of the COO Send call (P-62) rule (listed above). CoS unchanged. Would save a manifest for the rollback."
  echo "Nothing written."; exit 0
fi
if [ "${BUS_INSTALL_SCRATCH:-0}" = 1 ] && [ "$STATE" != "$HOME/loop1/state" ]; then :; else
  pgrep -f "openclaw.*gateway run" >/dev/null && { echo "Gateway is running. Stop it first: systemctl --user stop openclaw-loop1-gateway. Stop."; exit 1; }
fi
T="$BK/$(date +%Y%m%d-%H%M%S)-$$"; [ ! -e "$T" ] || { echo "backup folder exists. Stop."; exit 1; }; mkdir -p "$T"
cp -a "$CFG" "$T/openclaw.json"; for a in coo cho cfo clo; do mkdir -p "$T/ws/$a"; cp -a "$W/$a/AGENTS.md" "$T/ws/$a/AGENTS.md"; done
[ -d "$EXT" ] && cp -a "$EXT" "$T/event-bus-ext" || true
[ -d "$BUS" ] && cp -a "$BUS" "$T/bus" || true
echo "$T" > "$BK/LAST"; echo "backup: $T"
python3 "$HERE/step1.py" install "$W" "$CFG" "$BUS" "$T/manifest.json" || { echo "Install stopped before the plugin was copied. Config and rules are as they were or were restored from $T."; exit 1; }
mkdir -p "$EXT/node_modules" "$BUS"; cp "$PLUG/index.js" "$PLUG/openclaw.plugin.json" "$PLUG/package.json" "$EXT/"; rm -rf "$EXT/src"; cp -a "$PLUG/src" "$EXT/src"
[ -e "$EXT/node_modules/openclaw" ] || ln -s "$(dirname "$(dirname "$(readlink -f "$(command -v openclaw)")")")" "$EXT/node_modules/openclaw"
for a in coo cho cfo clo; do
  if [ -d "$W/$a/.git" ]; then git -C "$W/$a" add AGENTS.md; git -C "$W/$a" -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 bus step 1: purchases on the bus (APR-0158)" -- AGENTS.md || true; fi
done
echo "Done. Start the gateway again: systemctl --user start openclaw-loop1-gateway, then run the health check."
