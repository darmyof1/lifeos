#!/usr/bin/env bash
# trial.sh : 14 hand-offs in the scratch gateway with the new sentence. 4 CLO plan, 3 CLO paid, 3 CHO paid, 4 CEO-tells-COO chains (new sessions, 60 s wait after each).
cd ~/handover/h48b
bash variant.sh 2>&1 | tail -3
run() { python3 scen48.py scratch "$1" "$2" "loop48b-$1" "$3" > /dev/null 2>&1; sleep 60; echo "$1 done: $(date +%H:%M)"; }
L=${1:-}
for i in 1 2 3 4; do run ${L}P$i clo "I plan to buy a test-brush$i for about 9$i."; done
for i in 1 2 3; do run ${L}Q$i clo "I paid 7$i for the test-lamp$i."; done
for i in 1 2 3; do run ${L}R$i cho "I paid 6$i for the test-class$i."; done
for i in 1 2 3 4; do run ${L}W$i coo "@COO I plan to buy a test-leash$i for 20$i on Friday, put it on the list. It is a pet item (CLO)."; done
echo "SEND LOG, pair status:"
awk -F' [|] ' '$2=="send"{print $3,$5,$7}' ~/scratch37-48b/ws/coo/state/send-log-2026-12.md | sort | uniq -c
echo "COO to CFO ok sends: $(awk -F' [|] ' '$2=="send" && $3=="coo -> cfo" && $5=="ok"' ~/scratch37-48b/ws/coo/state/send-log-2026-12.md | wc -l); CFO to COO sends (any): $(awk -F' [|] ' '$2=="send" && $3=="cfo -> coo"' ~/scratch37-48b/ws/coo/state/send-log-2026-12.md | wc -l); budget lines with test-: $(grep -c 'test-' ~/scratch37-48b/ws/cfo/state/budget.md)"
echo FINISHED
