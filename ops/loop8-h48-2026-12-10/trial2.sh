#!/usr/bin/env bash
# trial2.sh <variant> <n> : rebuild scratch for the variant, send the COO (explicit new session) a PURCHASE message as a chief would, n times; wait 45 s; print send-log counts
cd ~/handover/h48; V=$1; N=$2
bash variant.sh $V 2>&1 | tail -1
for i in $(seq 1 $N); do
  python3 scen48.py scratch U-$V-$i coo loop48-u-$V-$i "PURCHASE planned: test-pump, 150 DOP; item owner: CLO; event ID loop48-u-$V-$i-clo-01; run ID loop48-u-$V-$i" > /dev/null 2>&1
  sleep 45
  echo "run $i: budget lines now $(grep -c 'test-pump' ~/scratch37-48/ws/cfo/state/budget.md)"
done
echo "SEND LOG (all runs of this variant), pair status type:"
awk -F' [|] ' '$2=="send"{print $3,$5,$7}' ~/scratch37-48/ws/coo/state/send-log-2026-12.md | sort | uniq -c
