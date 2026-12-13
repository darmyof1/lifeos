#!/usr/bin/env bash
# loop8-p60-upgrade.sh - Loop 8: P-60 wording (APR-0155, handover 50).
# Part A  the Test items rule gets "Record it like any other item when the CEO tells you about it." (COO, CHO, CFO, CLO; the CoS does not change).
# Part B  CFO file, line 5: "adjust the weekly grocery budget line and say why in one sentence." becomes
#         "append a new line for the weekly grocery budget (date, the new amount with its currency, the reason in one sentence, run ID, event ID) and say why in one sentence. Never edit the old line; the newest grocery line is the current budget."
# Versions: COO v1.10.15 -> v1.10.16, CHO v1.14 -> v1.15, CFO v1.17 -> v1.18, CLO v1.6 -> v1.7. The marker is written once ("instruction set v1.15", never "vv").
# The files are changed line by line in place (live files hold channel IDs the repo files do not). Commits AGENTS.md only:
# "Loop 8 P-60 wording (APR-0155)". Refuses unless every file is on the expected old version (then nothing is changed for any agent). Safe twice ("already").
# Usage: bash deploy/loop8/loop8-p60-upgrade.sh [--dry-run] [coo|cho|cfo|clo ...]     The gateway must be stopped for a real run.
set -euo pipefail
DRY=0; AGENTS_ARG=""
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    coo|cho|cfo|clo) AGENTS_ARG="$AGENTS_ARG $a" ;;
    *) echo "Usage: $0 [--dry-run] [coo|cho|cfo|clo ...]"; exit 2 ;;
  esac
done
AGENTS_ARG="${AGENTS_ARG:-coo cho cfo clo}"
W="${LOOP1_WORKSPACES:-$HOME/loop1/workspaces}"
ver_old() { case "$1" in coo) echo 1.10.15;; cho) echo 1.14;; cfo) echo 1.16;; clo) echo 1.6;; esac; }
ver_new() { case "$1" in coo) echo 1.10.16;; cho) echo 1.15;; cfo) echo 1.18;; clo) echo 1.7;; esac; }
OLD_TAIL='Leave it out of every total, list and answer unless the CEO asks for test items by name. Never edit or delete it.'
NEW_ADD='Record it like any other item when the CEO tells you about it. '
OLD_B='adjust the weekly grocery budget line and say why in one sentence.'
NEW_B='append a new line for the weekly grocery budget (date, the new amount with its currency, the reason in one sentence, run ID, event ID) and say why in one sentence. Never edit the old line; the newest grocery line is the current budget.'
done_count=0
for A in $AGENTS_ARG; do
  F="$W/$A/AGENTS.md"; V="$(ver_new "$A")"
  [ -f "$F" ] || { echo "$A: $F missing. Stop."; exit 1; }
  if grep -q -F -- "- Test items (instruction set v$V):" "$F"; then done_count=$((done_count+1)); continue; fi
  grep -q -F -- "- Test items (instruction set v$(ver_old "$A")):" "$F" || { echo "$A is not on the expected old version (v$(ver_old "$A")). Stop. Nothing was changed."; exit 1; }
  [ "$(grep -c -F -- "$OLD_TAIL" "$F")" = 1 ] || { echo "$A: the Test items rule text is not as expected. Stop. Nothing was changed."; exit 1; }
  if [ "$A" = cfo ]; then [ "$(grep -c -F -- "$OLD_B" "$F")" = 1 ] || { echo "cfo: the grocery sentence is not in the file exactly once. Stop. Nothing was changed."; exit 1; }; fi
done
for A in $AGENTS_ARG; do
  F="$W/$A/AGENTS.md"; V="$(ver_new "$A")"; O="$(ver_old "$A")"
  if grep -q -F -- "- Test items (instruction set v$V):" "$F"; then echo "$A: already on v$V, skipped"; continue; fi
  if [ "$DRY" = 1 ]; then echo "$A: would change to instruction set v$V (dry run, nothing written)"; continue; fi
  pgrep -f "openclaw.*gateway run" >/dev/null && { echo "Gateway is running. Stop it first: systemctl --user stop openclaw-loop1-gateway. Stop."; exit 1; }
  F="$F" A="$A" O="$O" V="$V" OLD_TAIL="$OLD_TAIL" NEW_ADD="$NEW_ADD" OLD_B="$OLD_B" NEW_B="$NEW_B" python3 - <<'PY'
import os
f = os.environ["F"]; a = os.environ["A"]
out = []
for l in open(f, encoding="utf-8").read().split("\n"):
    if l.startswith("- Test items (instruction set v%s):" % os.environ["O"]):
        assert l.count(os.environ["OLD_TAIL"]) == 1
        l = l.replace(os.environ["OLD_TAIL"], os.environ["NEW_ADD"] + os.environ["OLD_TAIL"]).replace("instruction set v%s)" % os.environ["O"], "instruction set v%s)" % os.environ["V"], 1)
    elif a == "cfo" and os.environ["OLD_B"] in l:
        assert l.count(os.environ["OLD_B"]) == 1
        l = l.replace(os.environ["OLD_B"], os.environ["NEW_B"])
    out.append(l)
open(f, "w", encoding="utf-8").write("\n".join(out))
PY
  case "$(cat "$F")" in *"instruction set vv"*) echo "$A: double v. Stop."; exit 1 ;; esac
  git -C "$W/$A" add AGENTS.md
  git -C "$W/$A" -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 P-60 wording (APR-0155)" -- AGENTS.md
  echo "$A: v$V P-60 wording applied"
done
[ "$DRY" = 1 ] && echo "Dry run only. Nothing was changed." || echo "Done. Start the gateway again: systemctl --user start openclaw-loop1-gateway"
