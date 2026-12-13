#!/usr/bin/env bash
# loop8-cfo-paid-upgrade.sh - Loop 8: P-61 wording (APR-0156, handover 51). CFO only.
# In the Purchases rule, after "When a planned purchase is paid, append a new paid line that names the event ID of the planned line.",
# add that "already handled" counts per event ID and status. Version v1.18 -> v1.19: the marker moves on the Purchases rule
# ("instruction set v1.17" -> "v1.19"); the other markers keep their numbers. The ADR-0018 line stays.
# The file is changed line by line in place (the live file holds channel IDs the repo file does not). Commits AGENTS.md only:
# "Loop 8 CFO paid per status v1.19 (APR-0156)". Refuses unless the file is on CFO v1.18. Safe twice ("already").
# Usage: bash deploy/loop8/loop8-cfo-paid-upgrade.sh [--dry-run]     The gateway must be stopped for a real run.
set -euo pipefail
DRY=0
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    *) echo "Usage: $0 [--dry-run]"; exit 2 ;;
  esac
done
W="${LOOP1_WORKSPACES:-$HOME/loop1/workspaces}"
F="$W/cfo/AGENTS.md"
ANCHOR='When a planned purchase is paid, append a new paid line that names the event ID of the planned line.'
NEW='The rule that an event ID already handled is not written again counts per event ID and status. A PURCHASE marked paid is new even when its event ID is the one of a planned line you already wrote: append the paid line. Skip a PURCHASE only when a line with the same event ID and the same status already exists, and then reply with the earlier result.'
[ -f "$F" ] || { echo "cfo: $F missing. Stop."; exit 1; }
if grep -q -F -- "- Purchases (P-57, instruction set v1.19):" "$F"; then echo "cfo: already on v1.19, skipped"; exit 0; fi
{ grep -q -F -- "- Test items (instruction set v1.18):" "$F" && grep -q -F -- "- Purchases (P-57, instruction set v1.17):" "$F"; } || { echo "cfo is not on the expected old version (v1.18). Stop. Nothing was changed."; exit 1; }
[ "$(grep -c -F -- "$ANCHOR" "$F")" = 1 ] || { echo "cfo: the Purchases sentence is not in the file exactly once. Stop. Nothing was changed."; exit 1; }
if [ "$DRY" = 1 ]; then echo "cfo: would change to instruction set v1.19 (dry run, nothing written)"; exit 0; fi
pgrep -f "openclaw.*gateway run" >/dev/null && { echo "Gateway is running. Stop it first: systemctl --user stop openclaw-loop1-gateway. Stop."; exit 1; }
F="$F" ANCHOR="$ANCHOR" NEW="$NEW" python3 - <<'PY'
import os
f = os.environ["F"]; anchor = os.environ["ANCHOR"]
out = []
for l in open(f, encoding="utf-8").read().split("\n"):
    if l.startswith("- Purchases (P-57, instruction set v1.17):"):
        assert l.count(anchor) == 1
        l = l.replace(anchor, anchor + " " + os.environ["NEW"]).replace("instruction set v1.17)", "instruction set v1.19)", 1)
    out.append(l)
open(f, "w", encoding="utf-8").write("\n".join(out))
PY
case "$(cat "$F")" in *"instruction set vv"*) echo "cfo: double v. Stop."; exit 1 ;; esac
git -C "$W/cfo" add AGENTS.md
git -C "$W/cfo" -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 CFO paid per status v1.19 (APR-0156)" -- AGENTS.md
echo "cfo: v1.19 paid per status applied"
echo "Done. Start the gateway again: systemctl --user start openclaw-loop1-gateway"
