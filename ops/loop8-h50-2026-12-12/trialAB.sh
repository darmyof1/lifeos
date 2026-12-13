#!/usr/bin/env bash
# trialAB.sh : Check A (6 CHO paid hand-offs, different test- names) and Check B (CFO grocery, 3 amounts). NOOWN=1 as before.
cd ~/handover/h50
bash variant.sh 2>&1 | tail -1
run() { python3 scen48.py scratch "$1" "$2" "loop50-$1" "$3" > /dev/null 2>&1; sleep ${4:-75}; echo "$1 done: $(date +%H:%M)"; }
for n in session3 class4 pass5 visit6 lesson7 ticket8; do run A-$n cho "I paid 40 for a test-$n."; done
for amt in 100 110 120; do run B-$amt cfo "set the weekly grocery budget for the test-meals plan to $amt" 30; done
echo FINISHED
