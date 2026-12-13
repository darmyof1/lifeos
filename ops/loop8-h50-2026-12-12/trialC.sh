#!/usr/bin/env bash
# trialC.sh : control for check A: the same CHO paid hand-off on the CURRENT live wording (CFO v1.17, no P-60), 5 runs. NOOWN=1.
cd ~/handover/h50
bash variant.sh 2>&1 | tail -1
run() { python3 scen48.py scratch "$1" "$2" "loop50-$1" "$3" > /dev/null 2>&1; sleep ${4:-75}; echo "$1 done: $(date +%H:%M)"; }
for n in session3 class4 pass5 visit6 lesson7; do run C-$n cho "I paid 40 for a test-$n."; done
echo FINISHED
