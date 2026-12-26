#!/usr/bin/env bash
# drive56.sh : the scored runs of handover 56 Part 1, one test script at a time. 1) old10 without the bus x3 (the first is the comparison mark), 2) install, 3) purchases x3, old10 x3, 4) hard cases 1-4 x 5 runs.
E=~/work56/deploy/loop8/bus-step1/eval; R=~/handover/h56/runs; cd $E
st() { printf 'time: %s AST\nstep: %s\nrequests done and passed: see runs/\ncost: see progress.json\nWAITING FOR CEO: no\n' "$(date '+%F %H:%M')" "$1" > ~/handover/h56/STATUS.txt; }
st "scored: building the scratch copy of the live layout"; bash $E/gw56.sh 56a 18982 stop; python3 $E/mk56.py 56a 18982 | tail -1
for r in 1 2 3; do [ -s $R/old10base-r$r.json ] && grep -q '"n": 10' $R/old10base-r$r.json && continue; python3 run56.py old10base $r > $R/log-old10base-r$r.txt 2>&1; done
st "scored: install on the scratch copy"; bash $E/gw56.sh 56a 18982 stop; bash $E/inst56.sh 56a > $R/log-install.txt 2>&1
for r in 1 2 3; do python3 run56.py purchases $r > $R/log-purchases-r$r.txt 2>&1; python3 run56.py old10 $r > $R/log-old10-r$r.txt 2>&1; done
for run in 1 2 3 4 5; do for c in 1 2 3 4; do st "scored: hard case $c, run $run (of 4 cases x 5 runs)"; [ -s $R/hard-c$c-r$run.json ] && continue; python3 hard56.py $c $run >> $R/log-hard.txt 2>&1; done; done
bash $E/gw56.sh 56a 18982 stop >/dev/null 2>&1; st "scored runs finished; checks and report next"; echo finished > $R/scored-done.txt
