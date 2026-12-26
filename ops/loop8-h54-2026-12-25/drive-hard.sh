#!/usr/bin/env bash
# drive-hard.sh : hard cases for the bus arm, 5 runs each, one script at a time (waits for any running test script).
cd ~/work54/deploy/loop8/bus-plugin/eval
while pgrep -f 'run54.py|hard54.py|drive54.sh' >/dev/null; do sleep 10; done
for run in 1 2 3 4 5; do for c in 1 2 3 4 5 6 7 8 9; do
  [ -s ~/handover/h54/runs/hard-c$c-r$run.json ] && continue
  python3 hard54.py $c $run >> ~/handover/h54/runs/log-hard.txt 2>&1
done; done
echo finished > ~/handover/h54/runs/hard-done.txt
