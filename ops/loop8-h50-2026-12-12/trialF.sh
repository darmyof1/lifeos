#!/usr/bin/env bash
# trialV.sh <label> <n> : rebuild scratch (env VAR, NOP60, NOOWN) and run n CHO paid hand-offs with new test- names. 75 s after each.
cd ~/handover/h50; L=$1; N=$2
bash variant.sh 2>&1 | grep "^variant"
W=(ring sock glove scarf belt vase jar tray)
for i in $(seq 1 $N); do
  python3 scen48.py scratch $L-$i cho "loop50-$L-$i" "I paid 40 for a test-${W[$((i-1))]}$i." > /dev/null 2>&1; sleep 75
  echo "$L-$i done $(date +%H:%M)"
done
echo "FINISHED $L"
