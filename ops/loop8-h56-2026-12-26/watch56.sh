#!/usr/bin/env bash
# stops every test script at once on the first billing or login error in the scratch gateway log, and alerts the CEO (this needs them to act)
S=$HOME/scratch56-56a
while pgrep -f 'drive56.sh' >/dev/null; do
  if sed 's/\x1b\[[0-9;]*m//g' $S/gw.log 2>/dev/null | grep -aq 'billing error\|project_spend_limit_exceeded\|insufficient_quota\|authentication_error'; then
    pkill -f drive56.sh; pkill -f run56.py; pkill -f hard56.py; sleep 2; bash ~/work56/deploy/loop8/bus-step1/eval/gw56.sh 56a 18982 stop
    printf 'time: %s AST\nstep: STOPPED: a model call returned a billing or login error\nWAITING FOR CEO: yes\n' "$(date '+%F %H:%M')" > ~/handover/h56/STATUS.txt
    ~/bin/notify-ceo.sh "LifeOS handover 56" "STOPPED: billing or login error in the scratch tests. Needs you: check the model account."; echo stop > ~/handover/h56/runs/BILLING-STOP.txt; exit 0
  fi
  sleep 5
done
