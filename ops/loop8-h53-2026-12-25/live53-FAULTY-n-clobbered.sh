#!/usr/bin/env bash
# live53.sh : waits until 04:05 AST, then 3 live CLO plan->paid pairs + the CFO spend question (explicit-session CLI route, synthetic test-...10 names).
cd ~/handover/h53
until [ "$(TZ=America/Halifax date +%H%M)" -ge 0405 ] && [ "$(TZ=America/Halifax date +%H%M)" -lt 0500 ]; do sleep 10; done
B=~/loop1/workspaces/cfo/state/budget.md
w() { sleep 8; for i in $(seq 1 30); do n=$(grep -F "$1" $B | awk -F'|' -v s="$2" '{x=$3; gsub(/ /,"",x); if (x==s) n++} END{print n+0}'); [ "$n" -ge 1 ] && break; sleep 4; done; sleep 12; }
for n in cushion10 pillow10 vase10; do
  python3 scen53.py live $n-plan clo "loop53-live-$n-a" "I plan to buy a test-$n for 450 on Friday." > /dev/null 2>&1; w test-$n planned
  python3 scen53.py live $n-paid clo "loop53-live-$n-b" "I paid 470 for the test-$n." > /dev/null 2>&1; w test-$n paid
  python3 scen53.py live $n-spent cfo "loop53-live-$n-c" "How much have I spent on test-$n?" > /dev/null 2>&1
  echo "$n done $(TZ=America/Halifax date +%H:%M)"
done
echo FINISHED
