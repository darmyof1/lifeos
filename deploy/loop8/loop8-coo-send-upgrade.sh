#!/usr/bin/env bash
# loop8-coo-send-upgrade.sh - Loop 8: P-62 send call rule (APR-0157, handover 53). COO only.
# Adds one rule after the Purchases rule: every sessions_send the COO makes names its fields (sessionKey agent:<id>:main, message, mode followup,
# timeoutSeconds 240; never watch, notify or resume). Version v1.10.16 -> v1.10.17; the marker is written once ("instruction set v1.10.17", never "vv").
# The file is changed line by line in place (the live file holds channel IDs the repo file does not). Commits AGENTS.md only:
# "Loop 8 COO send call v1.10.17 (APR-0157)". Refuses unless the file is on COO v1.10.16. Safe twice ("already").
# Usage: bash deploy/loop8/loop8-coo-send-upgrade.sh [--dry-run]     The gateway must be stopped for a real run.
set -euo pipefail
DRY=0
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    *) echo "Usage: $0 [--dry-run]"; exit 2 ;;
  esac
done
W="${LOOP1_WORKSPACES:-$HOME/loop1/workspaces}"
F="$W/coo/AGENTS.md"
RULE='- Send call (P-62, instruction set v1.10.17): every sessions_send you make to another agent uses exactly these fields: sessionKey agent:<id>:main (the id is cfo, clo, cho or cos), message (the whole task in plain words), mode followup, timeoutSeconds 240. Never set watch. Never use mode notify or resume. Do not look up the tool'"'"'s API files or list sessions first. The returned reply is the result. Resend the same message once, with the same fields, only if the call failed or returned queued and no reply came; never resend after a reply. Send the CFO each purchase once per item and status: if you already sent it in this conversation, do not send it again, even when a chief sends you the same PURCHASE or the event ID differs, and tell that chief the CFO already has it. When you route a purchase that the CEO told you to a chief to record, end your message with: The CFO has been told; do not send PURCHASE.'
[ -f "$F" ] || { echo "coo: $F missing. Stop."; exit 1; }
if grep -q -F -- "- Send call (P-62, instruction set v1.10.17):" "$F"; then echo "coo: already on v1.10.17, skipped"; exit 0; fi
grep -q -F -- "- Test items (instruction set v1.10.16):" "$F" || { echo "coo is not on the expected old version (v1.10.16). Stop. Nothing was changed."; exit 1; }
[ "$(grep -c -F -- "- Purchases (P-57, instruction set v1.10.14):" "$F")" = 1 ] || { echo "coo: the Purchases rule is not in the file exactly once. Stop. Nothing was changed."; exit 1; }
if [ "$DRY" = 1 ]; then echo "coo: would change to instruction set v1.10.17 (dry run, nothing written)"; exit 0; fi
pgrep -f "openclaw.*gateway run" >/dev/null && { echo "Gateway is running. Stop it first: systemctl --user stop openclaw-loop1-gateway. Stop."; exit 1; }
F="$F" RULE="$RULE" python3 - <<'PY'
import os
f = os.environ["F"]
out = []
for l in open(f, encoding="utf-8").read().split("\n"):
    out.append(l)
    if l.startswith("- Purchases (P-57, instruction set v1.10.14):"):
        out.append(os.environ["RULE"])
open(f, "w", encoding="utf-8").write("\n".join(out))
PY
case "$(cat "$F")" in *"instruction set vv"*) echo "coo: double v. Stop."; exit 1 ;; esac
git -C "$W/coo" add AGENTS.md
git -C "$W/coo" -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 COO send call v1.10.17 (APR-0157)" -- AGENTS.md
echo "coo: v1.10.17 send call applied"
echo "Done. Start the gateway again: systemctl --user start openclaw-loop1-gateway"
