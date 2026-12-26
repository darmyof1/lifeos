#!/usr/bin/env bash
# drive55.sh : the three scored repeats of the 40 requests, one test script at a time.
cd ~/work55/deploy/loop8/bus-plugin/eval
for r in 1 2 3; do
  grep -q '"n": 40' ~/handover/h55/runs/B-r$r.json 2>/dev/null && continue
  python3 run55.py $r > ~/handover/h55/runs/log-B-r$r.txt 2>&1
done
bash gw55.sh 55b 18971 stop >/dev/null 2>&1; echo finished > ~/handover/h55/runs/scored-done.txt
