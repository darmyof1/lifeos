#!/usr/bin/env bash
# loop8-purchase-rule-upgrade.sh - Loop 8: purchases reach the CFO (P-57, APR-0148, approved as written; the COO sentence "once per event ID and status" amended by APR-0150; the COO session key in the CLO and CHO rule by APR-0151).
# Adds the rule "- Purchases (P-57, instruction set ...)" once, as the new last rule of the agent file, with that file's version marker:
# COO v1.10.13 -> v1.10.14, CHO v1.12 -> v1.13, CFO v1.14 -> v1.15, CLO v1.4 -> v1.5. The CoS does not change (v1.11.1).
# Commits AGENTS.md only in the workspace git. Does not touch the OpenClaw config, state files or other agents.
# Refuses an agent unless it is on the expected old version with the currency rule as its last rule (then stops, nothing is changed for the others).
# The approved text says "v<version>", so the marker is written once: "instruction set v1.13", never "vv1.13".
# Safe to run twice ("already"). Usage: bash deploy/loop8/loop8-purchase-rule-upgrade.sh [coo|cho|cfo|clo] [--dry-run]   (no agent id = all four)
#        The gateway must be stopped for a real run: systemctl --user stop openclaw-loop1-gateway
set -euo pipefail
DRY=0; AGENTS_ARG=""
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    coo|cho|cfo|clo) AGENTS_ARG="$AGENTS_ARG $a" ;;
    *) echo "Usage: $0 [coo|cho|cfo|clo] [--dry-run]"; exit 2 ;;
  esac
done
AGENTS_ARG="${AGENTS_ARG:-coo cho cfo clo}"
W="${LOOP1_WORKSPACES:-$HOME/loop1/workspaces}"

read -r -d '' RULE_CHIEF <<'RULE' || true
- Purchases (P-57, instruction set v<version>): when the CEO tells you directly about a purchase with an amount, planned or paid, record it in your own file as you do today. Then send the COO one sessions_send message (sessionKey agent:coo:main) that starts with PURCHASE and says: planned or paid, what, the amount with its currency, and your event ID. Do not send it when the request came from the COO (the COO has already told the CFO), for a price the CEO only asks about, or for an amount that is not a purchase. When a planned purchase is later paid, record that in your file as a new line and send PURCHASE again, marked paid, with the event ID of the planned line. Never edit an old line.
RULE
read -r -d '' RULE_COO <<'RULE' || true
- Purchases (P-57, instruction set v<version>): when the CEO's own message to you holds a purchase with an amount, planned or paid, or when a chief sends you a message that starts with PURCHASE, send the CFO one sessions_send message: PURCHASE, planned or paid, what, the amount with its currency, who owns the item, and the event ID. Send it once per event ID and status; a paid message that carries the event ID of a planned purchase is new and is sent. Add one short line to your answer to the CEO that says the CFO was told and whether it is planned or paid. A purchase for the CFO's own domain (a budget, a fund) needs no PURCHASE message.
RULE
read -r -d '' RULE_CFO <<'RULE' || true
- Purchases (P-57, instruction set v<version>): when a message starts with PURCHASE, append one line to state/budget.md: date, what, planned or paid, the amount with its currency, who owns the item, run ID, event ID. A line marked planned is not spending and never changes a figure you report as spent; a line marked paid is spending. When a planned purchase is paid, append a new paid line that names the event ID of the planned line. Never edit an old line. Reply to the COO in one sentence. When the CEO tells you directly about a purchase, record it the same way and do not send PURCHASE.
RULE

ver_new() { case "$1" in coo) echo 1.10.14;; cho) echo 1.13;; cfo) echo 1.15;; clo) echo 1.5;; esac; }   # without the v: the template has it
ver_old() { case "$1" in coo) echo 1.10.13;; cho) echo 1.12;; cfo) echo 1.14;; clo) echo 1.4;; esac; }
rule_for() { case "$1" in coo) printf '%s' "$RULE_COO";; cfo) printf '%s' "$RULE_CFO";; *) printf '%s' "$RULE_CHIEF";; esac; }

# first pass: check every agent, so that nothing is changed if one is not ready
for A in $AGENTS_ARG; do
  F="$W/$A/AGENTS.md"
  [ -f "$F" ] || { echo "$A: $F missing. Stop."; exit 1; }
  grep -q -F -- '- Purchases (P-57, instruction set' "$F" && continue
  LAST="$(grep -v '^[[:space:]]*$' "$F" | tail -n 1)"
  case "$LAST" in
    "- Currency (instruction set v$(ver_old "$A")):"*) ;;
    *) echo "$A is not on the expected old version (v$(ver_old "$A") with the currency rule as last rule). Stop. Nothing was changed."; exit 1 ;;
  esac
done
for A in $AGENTS_ARG; do
  F="$W/$A/AGENTS.md"; V="$(ver_new "$A")"
  if grep -q -F -- '- Purchases (P-57, instruction set' "$F"; then echo "$A: already has the purchase rule, skipped"; continue; fi
  LINE="$(rule_for "$A")"; LINE="${LINE//<version>/$V}"
  case "$LINE" in *"instruction set vv"*) echo "$A: double v in the rule. Stop."; exit 1 ;; esac
  if [ "$DRY" = 1 ]; then
    echo "$A: would add this rule as the new last rule (instruction set v$V):"; printf '    %s\n' "$LINE"
    continue
  fi
  pgrep -f "openclaw.*gateway run" >/dev/null && { echo "Gateway is running. Stop it first: systemctl --user stop openclaw-loop1-gateway. Stop."; exit 1; }
  RULE_LINE="$LINE" F="$F" python3 - <<'PY'
import os
f = os.environ["F"]
s = open(f, encoding="utf-8").read()
if not s.endswith("\n"):
    s += "\n"
s += os.environ["RULE_LINE"] + "\n"
open(f, "w", encoding="utf-8").write(s)
PY
  git -C "$W/$A" add AGENTS.md
  git -C "$W/$A" -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 purchase rule v$V (APR-0148)" -- AGENTS.md
  echo "$A: v$V added the purchase rule"
done
[ "$DRY" = 1 ] && echo "Dry run only. Nothing was changed." || echo "Done. Start the gateway again: systemctl --user start openclaw-loop1-gateway"
