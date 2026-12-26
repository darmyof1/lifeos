#!/usr/bin/env bash
# watch-billing.sh : stops every test script at once if the scratch gateway log shows a billing error (handover 55 rule).
S=$HOME/scratch55-55b
while pgrep -f 'drive55.sh|drive-hard55.sh' >/dev/null; do
  if sed 's/\x1b\[[0-9;]*m//g' $S/gw.log 2>/dev/null | grep -aq 'billing error\|project_spend_limit_exceeded\|insufficient_quota'; then
    pkill -f drive55.sh; pkill -f drive-hard55.sh; pkill -f run55.py; pkill -f hard55.py; sleep 2
    bash ~/work55/deploy/loop8/bus-plugin/eval/gw55.sh 55b 18971 stop
    printf 'time: %s AST\nstep: STOPPED at once: a call returned a billing error\nrequests done and passed: see runs/\ncost today: see status.sh\nWAITING FOR CEO: yes (billing error)\n' "$(date '+%F %H:%M')" > ~/handover/h55/STATUS.txt
    echo billing-stop > ~/handover/h55/runs/BILLING-STOP.txt; exit 0
  fi
  sleep 5
done
