#!/usr/bin/env bash
# loop8-defect-fix-upgrade.sh - Loop 8: fix the known defects (P-59, APR-0153, approved as written).
# Part A  the stale "synthetic" lines are replaced by one real-data rule (all five agents).
# Part A2 USER.md is replaced by a neutral file (all five agents).
# Part B  CFO purchase rule: "Reply to the COO in one sentence." -> "Answer in your normal reply; do not use sessions_send to answer the COO."  (--no-part-b leaves it out)
# Part C  owner wording in the COO and CFO purchase rules (never a person's name).
# Part D  one new last rule "Test items" in the COO, CHO, CFO and CLO files (not the CoS).
# Versions: COO v1.10.14 -> v1.10.15, CoS v1.11.1 -> v1.11.2, CHO v1.13 -> v1.14, CFO v1.15 -> v1.16, CLO v1.5 -> v1.6.
# The files are changed line by line in place (the live files hold channel IDs the repo files do not). Commits AGENTS.md and USER.md only.
# Refuses an agent unless it is on the expected old version (then stops; nothing is changed for the others).
# The approved text says "v<version>": the marker is written once ("instruction set v1.14", never "vv1.14").
# Safe to run twice ("already"). Usage: bash deploy/loop8/loop8-defect-fix-upgrade.sh [coo|cos|cho|cfo|clo] [--dry-run] [--no-part-b]   (no agent id = all five)
#        The gateway must be stopped for a real run: systemctl --user stop openclaw-loop1-gateway
set -euo pipefail
DRY=0; PARTB=1; AGENTS_ARG=""
for a in "$@"; do
  case "$a" in
    --dry-run) DRY=1 ;;
    --no-part-b) PARTB=0 ;;
    coo|cos|cho|cfo|clo) AGENTS_ARG="$AGENTS_ARG $a" ;;
    *) echo "Usage: $0 [coo|cos|cho|cfo|clo] [--dry-run] [--no-part-b]"; exit 2 ;;
  esac
done
AGENTS_ARG="${AGENTS_ARG:-coo cos cho cfo clo}"
W="${LOOP1_WORKSPACES:-$HOME/loop1/workspaces}"

read -r -d '' RULE_REAL <<'RULE' || true
- Real data (instruction set v<version>): the CEO's information is real. Keep it inside the CEO's own Slack channels and your own workspace; never copy it into a repo or a test, and send it only where your allow-list lets you. Ask only for what the request needs. Never ask for a password, card number or account number; if a message holds one, tell the CEO to leave it out.
RULE
read -r -d '' RULE_TEST <<'RULE' || true
- Test items (instruction set v<version>): an item whose name starts with test- is a test. Leave it out of every total, list and answer unless the CEO asks for test items by name. Never edit or delete it.
RULE
read -r -d '' USER_TEXT <<'RULE' || true
# USER.md - the CEO
- No name is stored here. Real details are added by the CEO on the VM only (P-55); nothing real is ever committed to the repo.
- Time zone: AST (UTC-4) (APR-0015)
- Currency: DOP (APR-0147)
RULE

ver_new() { case "$1" in coo) echo 1.10.15;; cos) echo 1.11.2;; cho) echo 1.14;; cfo) echo 1.16;; clo) echo 1.6;; esac; }   # without the v: the template has it
ver_old() { case "$1" in coo) echo 1.10.14;; cos) echo 1.11.1;; cho) echo 1.13;; cfo) echo 1.15;; clo) echo 1.5;; esac; }
last_rule_start() { case "$1" in cos) echo "- Currency (instruction set v$(ver_old cos)):";; *) echo "- Purchases (P-57, instruction set v$(ver_old "$1")):";; esac; }

# first pass: check every agent, so that nothing is changed if one is not ready
for A in $AGENTS_ARG; do
  F="$W/$A/AGENTS.md"
  [ -f "$F" ] || { echo "$A: $F missing. Stop."; exit 1; }
  grep -q -F -- '- Real data (instruction set' "$F" && continue
  LAST="$(grep -v '^[[:space:]]*$' "$F" | tail -n 1)"
  case "$LAST" in
    "$(last_rule_start "$A")"*) ;;
    *) echo "$A is not on the expected old version (v$(ver_old "$A") with this last rule: $(last_rule_start "$A")). Stop. Nothing was changed."; exit 1 ;;
  esac
  grep -q -i 'synthetic' "$F" || { echo "$A: no stale synthetic line found. Stop. Nothing was changed."; exit 1; }
  [ -f "$W/$A/USER.md" ] || { echo "$A: USER.md missing. Stop."; exit 1; }
  grep -q -F -- 'SYNTHETIC TEST PERSONA' "$W/$A/USER.md" || { echo "$A: USER.md is not the old test persona. Stop. Nothing was changed."; exit 1; }
done
for A in $AGENTS_ARG; do
  F="$W/$A/AGENTS.md"; U="$W/$A/USER.md"; V="$(ver_new "$A")"
  if grep -q -F -- '- Real data (instruction set' "$F"; then echo "$A: already has the defect fix, skipped"; continue; fi
  REAL="${RULE_REAL//<version>/$V}"; TEST="${RULE_TEST//<version>/$V}"
  case "$REAL$TEST" in *"instruction set vv"*) echo "$A: double v in a rule. Stop."; exit 1 ;; esac
  if [ "$DRY" = 1 ]; then
    echo "$A: would change to instruction set v$V (dry run, nothing written)"
    RULE_REAL_LINE="$REAL" RULE_TEST_LINE="$TEST" USER_NEW="$USER_TEXT" F="$F" A="$A" PARTB="$PARTB" python3 - <<'PY'
import os, re
def transform(s, a, real, test, partb):
    lines = s.split("\n"); out = []; done = False; removed = 0
    for l in lines:
        if re.match(r"- All (data|amounts) in Loop \d (is|are) synthetic", l):
            removed += 1
            if not done: out.append(real); done = True
            continue
        out.append(l)
    assert done, "no synthetic line"
    t = "\n".join(out)
    if a == "cfo":
        if partb:
            assert t.count("Reply to the COO in one sentence.") == 1, "part B sentence"
            t = t.replace("Reply to the COO in one sentence.", "Answer in your normal reply; do not use sessions_send to answer the COO.")
        assert t.count("who owns the item") == 1, "part C sentence"
        t = t.replace("who owns the item", "the chief that owns the item (CLO or CHO), never a person's name")
    if a == "coo":
        assert t.count("who owns the item") == 1, "part C sentence"
        t = t.replace("who owns the item", "which chief owns the item (CLO or CHO), never a person's name")
    if a != "cos":
        t = t.rstrip("\n") + "\n" + test + "\n"
    return t, removed
if __name__ == "__main__":
    f = os.environ["F"]
    s = open(f, encoding="utf-8").read()
    t, removed = transform(s, os.environ["A"], os.environ["RULE_REAL_LINE"], os.environ["RULE_TEST_LINE"], os.environ["PARTB"] == "1")
    print("    %d stale line(s) removed, 1 real-data rule added, %d line(s) in the file after" % (removed, len(t.split("\n"))))
PY
    continue
  fi
  pgrep -f "openclaw.*gateway run" >/dev/null && { echo "Gateway is running. Stop it first: systemctl --user stop openclaw-loop1-gateway. Stop."; exit 1; }
  RULE_REAL_LINE="$REAL" RULE_TEST_LINE="$TEST" USER_NEW="$USER_TEXT" F="$F" U="$U" A="$A" PARTB="$PARTB" python3 - <<'PY'
import os, re
a = os.environ["A"]
s = open(os.environ["F"], encoding="utf-8").read()
real, test, partb = os.environ["RULE_REAL_LINE"], os.environ["RULE_TEST_LINE"], os.environ["PARTB"] == "1"
lines = s.split("\n"); out = []; done = False
for l in lines:
    if re.match(r"- All (data|amounts) in Loop \d (is|are) synthetic", l):
        if not done: out.append(real); done = True
        continue
    out.append(l)
assert done, "no synthetic line"
t = "\n".join(out)
if a == "cfo":
    if partb:
        assert t.count("Reply to the COO in one sentence.") == 1, "part B sentence"
        t = t.replace("Reply to the COO in one sentence.", "Answer in your normal reply; do not use sessions_send to answer the COO.")
    assert t.count("who owns the item") == 1, "part C sentence"
    t = t.replace("who owns the item", "the chief that owns the item (CLO or CHO), never a person's name")
if a == "coo":
    assert t.count("who owns the item") == 1, "part C sentence"
    t = t.replace("who owns the item", "which chief owns the item (CLO or CHO), never a person's name")
if a != "cos":
    t = t.rstrip("\n") + "\n" + test + "\n"
open(os.environ["F"], "w", encoding="utf-8").write(t)
open(os.environ["U"], "w", encoding="utf-8").write(os.environ["USER_NEW"] + "\n")
PY
  git -C "$W/$A" add AGENTS.md USER.md
  git -C "$W/$A" -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 defect fix v$V (APR-0153)" -- AGENTS.md USER.md
  echo "$A: v$V defect fix applied"
done
[ "$DRY" = 1 ] && echo "Dry run only. Nothing was changed." || echo "Done. Start the gateway again: systemctl --user start openclaw-loop1-gateway"
