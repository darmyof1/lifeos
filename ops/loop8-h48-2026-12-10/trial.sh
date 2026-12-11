#!/usr/bin/env bash
# trial.sh <variant> <n> : rebuild scratch for the variant, run the CLO purchase n times (new sessions), wait 60 s after each, print send-log counts per pair and result
cd ~/handover/h48; V=$1; N=$2
bash variant.sh $V 2>&1 | tail -1
for i in $(seq 1 $N); do
  python3 scen48.py scratch T-$V-$i clo loop48-t-$V-$i "I plan to buy a test-pump for about 150." > /dev/null 2>&1
  sleep 60
  echo "run $i: budget lines now $(grep -c 'test-pump' ~/scratch37-48/ws/cfo/state/budget.md)"
done
echo "SEND LOG (all runs of this variant), pair and result:"
awk -F' [|] ' '$2=="send"{print $3,$5,$7}' ~/scratch37-48/ws/coo/state/send-log-2026-12.md | sort | uniq -c
