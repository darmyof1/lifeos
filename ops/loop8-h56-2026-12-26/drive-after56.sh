#!/usr/bin/env bash
E=~/work56/deploy/loop8/bus-step1/eval; R=~/handover/h56/runs; cd $E
st() { printf 'time: %s AST\nstep: %s\nWAITING FOR CEO: no\n' "$(date '+%F %H:%M')" "$1" > ~/handover/h56/STATUS.txt; }
st "rerun of hard case 4 run 5 (a test fault in the first attempt)"; bash $E/gw56.sh 56a 18982 start >/dev/null 2>&1; python3 hard56.py 4 5 >> $R/log-hard.txt 2>&1
st "rerun of purchases repeat 2 (a test fault in the first attempt)"; python3 run56.py purchases 2 > $R/log-purchases-r2.txt 2>&1
bash $E/gw56.sh 56a 18982 stop >/dev/null 2>&1
st "chiefs' file comparison with made-up channel IDs"; bash $E/parity56.sh > $R/parity56.txt 2>&1
for i in 1 2 3 4 5 6; do
  st "diagnosis of old-way request 7, run $i of 6 with and without the bus"
  bash $E/gw56.sh 56a 18982 reset >/dev/null 2>&1; RUN_TAG=diag python3 run56.py old10 $i 7 7 >> $R/log-diag-bus.txt 2>&1
  bash $E/gw56.sh 56b 18983 reset >/dev/null 2>&1; SCR=56b PORT=18983 RUN_TAG=diag python3 run56.py old10base $i 7 7 >> $R/log-diag-base.txt 2>&1
done
bash $E/gw56.sh 56a 18982 stop >/dev/null 2>&1; bash $E/gw56.sh 56b 18983 stop >/dev/null 2>&1; st "all checks finished; summary next"; echo finished > $R/after-done.txt
