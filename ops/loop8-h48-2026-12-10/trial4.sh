#!/usr/bin/env bash
# trial4.sh <variant> <n> : only the chain that failed with the candidate: the CEO tells the COO about a planned pet purchase (the COO asks the CLO and the CFO in parallel). n new sessions, 45 s wait after each.
cd ~/handover/h48; V=$1; N=$2
bash variant.sh $V 2>&1 | tail -1
for i in $(seq 1 $N); do
  python3 scen48.py scratch X-$V-$i coo loop48-x-$V-$i "@COO I plan to buy a test-leash for 200 on Friday, put it on the list. It is a pet item (CLO)." > /dev/null 2>&1
  sleep 45
done
echo "variant $V runs $N: CFO sends to the COO by result (count):"
awk -F' [|] ' '$2=="send" && $3=="cfo -> coo"{print $5,$7}' ~/scratch37-48/ws/coo/state/send-log-2026-12.md | sort | uniq -c
echo "COO sends to the CFO: $(awk -F' [|] ' '$2=="send" && $3=="coo -> cfo"' ~/scratch37-48/ws/coo/state/send-log-2026-12.md | wc -l); lines landed: $(grep -c 'test-leash' ~/scratch37-48/ws/cfo/state/budget.md)"
