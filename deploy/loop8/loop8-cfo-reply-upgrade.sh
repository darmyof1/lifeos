#!/usr/bin/env bash
# loop8-cfo-reply-upgrade.sh - Loop 8: CFO reply sentence (handover 48b, APR-0154, class 1 under P-59).
# In the CFO purchase rule, the sentence
#   "Answer in your normal reply; do not use sessions_send to answer the COO."
# becomes
#   "Your reply to the PURCHASE message is your normal reply; never use sessions_send to the COO to confirm, answer or report on it."
# CFO v1.16 -> v1.17: the marker of the changed rule becomes "instruction set v1.17" (written once, never "vv").
# Only the CFO AGENTS.md changes, line by line in place (the live file holds a channel ID the repo file does not).
# Refuses unless the file is on v1.16 with the old sentence. Safe to run twice ("already").
# Usage: bash deploy/loop8/loop8-cfo-reply-upgrade.sh [--dry-run]
#        The gateway must be stopped for a real run: systemctl --user stop openclaw-loop1-gateway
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
OLD='Answer in your normal reply; do not use sessions_send to answer the COO.'
NEW='Your reply to the PURCHASE message is your normal reply; never use sessions_send to the COO to confirm, answer or report on it.'
[ -f "$F" ] || { echo "cfo: $F missing. Stop."; exit 1; }
if grep -q -F -- "$NEW" "$F" && grep -q -F -- '- Purchases (P-57, instruction set v1.17):' "$F"; then echo "cfo: already has the reply sentence (v1.17), skipped"; exit 0; fi
grep -q -F -- 'instruction set v1.16' "$F" || { echo "cfo is not on the expected old version (v1.16). Stop. Nothing was changed."; exit 1; }
[ "$(grep -c -F -- "$OLD" "$F")" = 1 ] || { echo "cfo: the old sentence is not in the file exactly once. Stop. Nothing was changed."; exit 1; }
[ "$(grep -c -F -- '- Purchases (P-57, instruction set v1.15):' "$F")" = 1 ] || { echo "cfo: the purchase rule marker v1.15 is not there exactly once. Stop. Nothing was changed."; exit 1; }
if [ "$DRY" = 1 ]; then echo "cfo: would change the purchase rule to instruction set v1.17 (dry run, nothing written)"; echo "Dry run only. Nothing was changed."; exit 0; fi
pgrep -f "openclaw.*gateway run" >/dev/null && { echo "Gateway is running. Stop it first: systemctl --user stop openclaw-loop1-gateway. Stop."; exit 1; }
F="$F" OLD="$OLD" NEW="$NEW" python3 - <<'PY'
import os
f = os.environ["F"]
out = []
for l in open(f, encoding="utf-8").read().split("\n"):
    if l.startswith("- Purchases (P-57, instruction set v1.15):"):
        assert l.count(os.environ["OLD"]) == 1
        l = l.replace(os.environ["OLD"], os.environ["NEW"]).replace("instruction set v1.15)", "instruction set v1.17)", 1)
    out.append(l)
open(f, "w", encoding="utf-8").write("\n".join(out))
PY
case "$(cat "$F")" in *"instruction set vv"*) echo "cfo: double v. Stop."; exit 1 ;; esac
git -C "$W/cfo" add AGENTS.md
git -C "$W/cfo" -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 CFO reply v1.17 (APR-0154)" -- AGENTS.md
echo "cfo: v1.17 reply sentence applied"
echo "Done. Start the gateway again: systemctl --user start openclaw-loop1-gateway"
