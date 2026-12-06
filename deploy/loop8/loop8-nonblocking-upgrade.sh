#!/usr/bin/env bash
# loop8-nonblocking-upgrade.sh - Loop 8: P-56, calendar entries are non-blocking by default (CoS v1.10.2 becomes v1.11) (APR-0146, approved as written).
# Two edits to the CoS instruction file only: (A1) one sentence of the Overlaps rule is replaced, (A2) one new last rule is added.
# Commits AGENTS.md only in the CoS workspace git. Does not touch the OpenClaw config, state files or other agents.
# Refuses unless the file is on v1.10.2. Safe to run twice ("already"). A half-applied file is refused.
# Usage: bash deploy/loop8/loop8-nonblocking-upgrade.sh [--dry-run]
#        The gateway must be stopped for a real run: systemctl --user stop openclaw-loop1-gateway
set -euo pipefail
DRY=0
case "${1:-}" in
  "") ;;
  --dry-run) DRY=1 ;;
  *) echo "Usage: $0 [--dry-run]"; exit 2 ;;
esac
W="${LOOP1_WORKSPACES:-$HOME/loop1/workspaces}"
F="$W/cos/AGENTS.md"
OLD_TEXT='check the journal for an entry that overlaps it in time on the same day'
NEW_TEXT='check the journal for an entry that carries block=busy in its detail column and overlaps it in time on the same day'
read -r -d '' RULE <<'RULE' || true
- Non-blocking by default (P-56, instruction set v1.11): every entry is non-blocking unless the CEO's own words, quoted in the message you received, say that the entry is blocking or busy. Write block=busy in the detail column of such an entry (together with privacy=high when both apply, separated by a semicolon); write nothing for every other entry. An entry that carries no block=busy never counts as an overlap, in either direction, and entries written before this rule are non-blocking. An entry may cover a whole day or more than one day (a trip, a vacation): write the start at 00:00 of its first day and the end at 00:00 of the day after its last day; the name carries the date of the first day. To change an entry between blocking and non-blocking, do it as a move: the old line again with status moved, then the new line with status written, same times, with or without block=busy. Deletes, the journal rules and the privacy mark are unchanged. Do not ask whether an entry should be non-blocking.
RULE
[ -f "$F" ] || { echo "cos: $F missing. Stop."; exit 1; }
has_rule=0; has_edit=0
grep -q -F -- '- Non-blocking by default (P-56, instruction set' "$F" && has_rule=1
grep -q -F -- "$NEW_TEXT" "$F" && has_edit=1
if [ "$has_rule" = 1 ] && [ "$has_edit" = 1 ]; then echo "cos: already has the non-blocking rule, skipped"; exit 0; fi
if [ "$has_rule" != "$has_edit" ]; then echo "cos: only half of the change is in the file. Stop."; exit 1; fi
grep -q -F -- "instruction set v1.10.2" "$F" || { echo "cos is not on v1.10.2. Run the earlier upgrades first. Stop."; exit 1; }
[ "$(grep -c -F -- "$OLD_TEXT" "$F")" = 1 ] || { echo "cos: the Overlaps sentence is not there exactly once. Stop."; exit 1; }
if [ "$DRY" = 1 ]; then
  echo "cos: would replace in the Overlaps rule: $OLD_TEXT"
  echo "cos:                              with: $NEW_TEXT"
  echo "cos: would add this rule as the new last rule (instruction set v1.11):"; printf '    %s\n' "$RULE"
  echo "Dry run only. Nothing was changed."; exit 0
fi
pgrep -f "openclaw.*gateway run" >/dev/null && { echo "Gateway is running. Stop it first: systemctl --user stop openclaw-loop1-gateway. Stop."; exit 1; }
OLD_TEXT="$OLD_TEXT" NEW_TEXT="$NEW_TEXT" RULE_LINE="$RULE" F="$F" python3 - <<'PY'
import os
f = os.environ["F"]
s = open(f, encoding="utf-8").read()
if s.count(os.environ["OLD_TEXT"]) != 1:
    raise SystemExit("the Overlaps sentence is not there exactly once")
s = s.replace(os.environ["OLD_TEXT"], os.environ["NEW_TEXT"], 1)
if not s.endswith("\n"):
    s += "\n"
s += os.environ["RULE_LINE"] + "\n"
open(f, "w", encoding="utf-8").write(s)
PY
git -C "$W/cos" add AGENTS.md
git -C "$W/cos" -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 non-blocking rule v1.11 (APR-0146)" -- AGENTS.md
echo "cos: v1.11 added the non-blocking rule and changed one sentence of the Overlaps rule"
echo "Done. Start the gateway again: systemctl --user start openclaw-loop1-gateway"
