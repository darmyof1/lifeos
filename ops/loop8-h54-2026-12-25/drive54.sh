#!/usr/bin/env bash
# drive54.sh : the 28-request runs, one script at a time: B1 A1 B2 A2 B3 A3 (each on fresh state). Scratch only.
cd ~/work54/deploy/loop8/bus-plugin/eval
while pgrep -f 'run54.py' >/dev/null; do sleep 10; done
for r in 1 2 3; do for arm in B A; do
  [ -s ~/handover/h54/runs/$arm-r$r.json ] && grep -q '"n": 28' ~/handover/h54/runs/$arm-r$r.json && continue
  python3 run54.py $arm $r >> ~/handover/h54/runs/log-$arm-r$r.txt 2>&1
  bash ~/handover/h54/gw54.sh $([ $arm = A ] && echo 54a 18961 || echo 54b 18962) stop >/dev/null 2>&1
  python3 - <<'PY'
import json,os;d=json.load(open(os.path.expanduser("~/handover/h54/progress.json")))
PY
done; done
echo finished > ~/handover/h54/runs/drive-done.txt
