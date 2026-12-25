#!/usr/bin/env bash
cd ~/handover/h53
B=~/loop1/workspaces/cfo/state/budget.md
w() { local item=$1 st=$2; sleep 8; for i in $(seq 1 30); do c=$(grep -F "$item " $B | grep -c "| $st |"); [ "$c" -ge 1 ] && break; sleep 4; done; sleep 12; }
for it in pillow10 vase10; do
  python3 scen53.py live $it-paid2 clo "loop53-live-$it-b" "I paid 470 for the test-$it." > /dev/null 2>&1; w test-$it paid
done
for it in cushion10 pillow10 vase10; do
  python3 scen53.py live $it-spent2 cfo "loop53-live-$it-c" "How much have I spent on test-$it?" > /dev/null 2>&1
done
echo FINISHED
