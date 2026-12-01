#!/usr/bin/env bash
# loop8-domain-rule-upgrade.sh - Loop 8 step 3: the domain rule for the CHO (v1.11), CFO (v1.13) and CLO (v1.3) (APR-0144, approved as written, Option A).
# Adds the rule "- Domains (instruction set ...)" once, as the new last rule of the agent file. For the CFO the rule also ends with the
# savings sentence (Part B). Commits AGENTS.md only in the workspace git. Does not touch the OpenClaw config, state files or other agents.
# Refuses unless the agent is on the expected old version (CHO v1.10, CFO v1.12, CLO v1.2). Safe to run twice ("already").
# Usage: bash deploy/loop8/loop8-domain-rule-upgrade.sh [cho|cfo|clo] [--dry-run]     (no agent id = all three)
#        The gateway must be stopped for a real run: systemctl --user stop openclaw-loop1-gateway
set -euo pipefail
DRY=0; AGENTS_ARG=""
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    cho|cfo|clo) AGENTS_ARG="$AGENTS_ARG $a" ;;
    *) echo "Usage: $0 [cho|cfo|clo] [--dry-run]"; exit 2 ;;
  esac
done
AGENTS_ARG="${AGENTS_ARG:-cho cfo clo}"
W="${LOOP1_WORKSPACES:-$HOME/loop1/workspaces}"

read -r -d '' RULE_TEMPLATE <<'RULE' || true
- Domains (instruction set <version>): who holds what. CHO: sleep, workouts, nutrition, supplements and other health. CFO: budgets, spending, investments, savings and money set aside. CLO: everything else personal: TV shows, travel and trips, hobbies, pets, home projects, vehicles, e-commerce orders. CoS: the calendar. Before you propose a file for a new topic, decide which of these holds it. If it is not yours, answer in one sentence that names the chief (for example: That belongs to the CLO.), propose nothing, create no file and write nothing. If the request has two parts, keep your own part and say which part goes to the other chief through the COO, as today.
RULE
read -r -d '' CFO_EXTRA <<'EXTRA' || true
Money the CEO sets aside for a purpose (a gift fund, a trip fund) is a saving, not an investment: treat it as a new topic under the New topics rule (file state/<topic>.md, columns date, what, amount, running balance, run ID, event ID). The investments file is only for invested funds with contributions and growth.
EXTRA

ver_new() { case "$1" in cho) echo v1.11;; cfo) echo v1.13;; clo) echo v1.3;; esac; }
ver_old() { case "$1" in cho) echo v1.10;; cfo) echo v1.12;; clo) echo v1.2;; esac; }
rule_for() { local r="${RULE_TEMPLATE//<version>/$(ver_new "$1")}"; [ "$1" = cfo ] && r="$r $CFO_EXTRA"; printf '%s' "$r"; }

for A in $AGENTS_ARG; do
  F="$W/$A/AGENTS.md"
  [ -f "$F" ] || { echo "$A: $F missing. Stop."; exit 1; }
  if grep -q -F -- '- Domains (instruction set' "$F"; then echo "$A: already has the domain rule, skipped"; continue; fi
  OLD="$(ver_old "$A")"
  grep -q -F -- "- New topics (instruction set $OLD)" "$F" || { echo "$A is not on $OLD. Run the earlier upgrades first. Stop."; exit 1; }
  if [ "$DRY" = 1 ]; then
    echo "$A: would add this rule as the new last rule (instruction set $(ver_new "$A")):"; printf '    %s\n' "$(rule_for "$A")"
    continue
  fi
  pgrep -f "openclaw.*gateway run" >/dev/null && { echo "Gateway is running. Stop it first: systemctl --user stop openclaw-loop1-gateway. Stop."; exit 1; }
  RULE_LINE="$(rule_for "$A")" F="$F" python3 - <<'PY'
import os
f = os.environ["F"]
s = open(f, encoding="utf-8").read()
if not s.endswith("\n"):
    s += "\n"
s += os.environ["RULE_LINE"] + "\n"
open(f, "w", encoding="utf-8").write(s)
PY
  git -C "$W/$A" add AGENTS.md
  git -C "$W/$A" -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 domain rule $(ver_new "$A") (APR-0144)" -- AGENTS.md
  echo "$A: $(ver_new "$A") added the domain rule"
done
[ "$DRY" = 1 ] && echo "Dry run only. Nothing was changed." || echo "Done. Start the gateway again: systemctl --user start openclaw-loop1-gateway"
