#!/usr/bin/env bash
# loop8-currency-rule-upgrade.sh - Loop 8: the currency rule for all five agents, "no currency means DOP" (APR-0147, approved as written).
# Adds the rule "- Currency (instruction set ...)" once, as the new last rule of the agent file, with that file's version marker:
# COO v1.10.12 -> v1.10.13, CHO v1.11 -> v1.12, CFO v1.13 -> v1.14, CLO v1.3 -> v1.4, CoS v1.11 -> v1.11.1.
# Commits AGENTS.md only in the workspace git. Does not touch the OpenClaw config, state files or other agents.
# Refuses an agent unless it is on the expected old version (a CoS still on v1.10.2 is reported as not done, the others go on).
# Safe to run twice ("already"). Usage: bash deploy/loop8/loop8-currency-rule-upgrade.sh [coo|cos|cho|cfo|clo] [--dry-run]   (no agent id = all five)
#        The gateway must be stopped for a real run: systemctl --user stop openclaw-loop1-gateway
set -euo pipefail
DRY=0; AGENTS_ARG=""
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    coo|cos|cho|cfo|clo) AGENTS_ARG="$AGENTS_ARG $a" ;;
    *) echo "Usage: $0 [coo|cos|cho|cfo|clo] [--dry-run]"; exit 2 ;;
  esac
done
AGENTS_ARG="${AGENTS_ARG:-coo cos cho cfo clo}"
W="${LOOP1_WORKSPACES:-$HOME/loop1/workspaces}"

read -r -d '' RULE_TEMPLATE <<'RULE' || true
- Currency (instruction set v<version>): an amount with no currency is DOP. When you write an amount without a currency, write DOP next to it.
RULE

ver_new() { case "$1" in coo) echo v1.10.13;; cos) echo v1.11.1;; cho) echo v1.12;; cfo) echo v1.14;; clo) echo v1.4;; esac; }
# the marker that proves the file is on the expected old version
old_marker() { case "$1" in
  coo) echo '- Status questions (instruction set v1.10.12)';;
  cos) echo '- Non-blocking by default (P-56, instruction set v1.11)';;
  cho) echo '- Domains (instruction set v1.11)';;
  cfo) echo '- Domains (instruction set v1.13)';;
  clo) echo '- Domains (instruction set v1.3)';;
esac; }

rc=0; notdone=""
for A in $AGENTS_ARG; do
  F="$W/$A/AGENTS.md"
  [ -f "$F" ] || { echo "$A: $F missing. Stop."; exit 1; }
  if grep -q -F -- '- Currency (instruction set' "$F"; then echo "$A: already has the currency rule, skipped"; continue; fi
  if ! grep -q -F -- "$(old_marker "$A")" "$F"; then
    if [ "$A" = cos ]; then echo "cos: not on v1.11 yet (handover 44 first), not done"; notdone="$notdone cos"; continue; fi
    echo "$A is not on the expected old version. Run the earlier upgrades first. Stop."; exit 1
  fi
  if [ "$DRY" = 1 ]; then
    echo "$A: would add this rule as the new last rule (instruction set $(ver_new "$A")):"; printf '    %s\n' "${RULE_TEMPLATE//<version>/$(ver_new "$A" | sed s/^v//)}"
    continue
  fi
  pgrep -f "openclaw.*gateway run" >/dev/null && { echo "Gateway is running. Stop it first: systemctl --user stop openclaw-loop1-gateway. Stop."; exit 1; }
  RULE_LINE="${RULE_TEMPLATE//<version>/$(ver_new "$A" | sed s/^v//)}" F="$F" python3 - <<'PY'
import os
f = os.environ["F"]
s = open(f, encoding="utf-8").read()
if not s.endswith("\n"):
    s += "\n"
s += os.environ["RULE_LINE"] + "\n"
open(f, "w", encoding="utf-8").write(s)
PY
  git -C "$W/$A" add AGENTS.md
  git -C "$W/$A" -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 currency rule $(ver_new "$A") (APR-0147)" -- AGENTS.md
  echo "$A: $(ver_new "$A") added the currency rule"
done
[ -n "$notdone" ] && echo "Not done:$notdone"
[ "$DRY" = 1 ] && echo "Dry run only. Nothing was changed." || echo "Done. Start the gateway again: systemctl --user start openclaw-loop1-gateway"
exit $rc
