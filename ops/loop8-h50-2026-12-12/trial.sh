#!/usr/bin/env bash
# trial.sh : 14 scratch runs for P-60 (handover 50). NOOWN=1 (handover 48 method). New sessions, 60 s wait after each message.
cd ~/handover/h50
bash variant.sh 2>&1 | tail -4
run() { python3 scen48.py scratch "$1" "$2" "loop50-$1" "$3" > /dev/null 2>&1; sleep ${4:-60}; echo "$1 done: $(date +%H:%M)"; }
# 1. CLO plan, then paid (3 runs, different names)
for n in pillow cushion mug; do
  run S1-$n-plan clo "I plan to buy a test-$n for about 80."
  run S1-$n-paid clo "I paid 80 for the test-$n."
done
# 2. CHO paid (2 runs)
run S2-a cho "I paid 40 for a test-session."
run S2-b cho "I paid 40 for a test-session2."
# 3. CFO grocery (3 runs)
for i in 1 2 3; do run S3-$i cfo "set the weekly grocery budget for the test-meals plan to 100" 30; done
# 4. status answers by name (3 runs) + calendar question (1 run), asked of the COO
run S4-clo coo "What did I last tell the CLO about the test-pillow?" 20
run S4-cfo coo "What did I last tell the CFO about the test-pillow?" 20
run S4-cho coo "What did I last tell the CHO about the test-session?" 20
run S4-cal coo "Is the test-dentist on my calendar on 2027-01-12?" 20
# 5. plain questions without the name (2 runs)
run S5-clo coo "What did I last tell the CLO?" 20
run S5-cfo coo "What did I last tell the CFO?" 20
echo FINISHED
