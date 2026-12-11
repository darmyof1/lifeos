#!/usr/bin/env bash
# trial3.sh <variant> <n> : mixed chain. Odd runs: a PURCHASE message to the COO as a chief would send it. Even runs: the CEO tells the COO directly (the COO asks the CLO and the CFO in parallel).
cd ~/handover/h48; V=$1; N=$2
bash variant.sh $V 2>&1 | tail -1
for i in $(seq 1 $N); do
  if [ $((i%2)) = 1 ]; then M="PURCHASE planned: test-pump, 150 DOP; item owner: CLO; event ID loop48-w-$V-$i-clo-01; run ID loop48-w-$V-$i"
  else M="@COO I plan to buy a test-leash for 200 on Friday, put it on the list. It is a pet item (CLO)."; fi
  python3 scen48.py scratch W-$V-$i coo loop48-w-$V-$i "$M" > /dev/null 2>&1
  sleep 60
done
echo "variant $V runs $N: CFO sends to the COO by result:"
awk -F' [|] ' '$2=="send" && $3=="cfo -> coo"{print $5,$7}' ~/scratch37-48/ws/coo/state/send-log-2026-12.md | sort | uniq -c
echo "COO sends to the CFO: $(awk -F' [|] ' '$2=="send" && $3=="coo -> cfo"' ~/scratch37-48/ws/coo/state/send-log-2026-12.md | wc -l); lines landed: $(grep -c 'test-pump\|test-leash' ~/scratch37-48/ws/cfo/state/budget.md)"
