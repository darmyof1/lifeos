#!/usr/bin/env bash
cd ~/work55/deploy/loop8/bus-plugin/eval
while pgrep -f 'run55.py|hard55.py|drive55.sh' >/dev/null; do sleep 10; done
for run in 1 2 3 4 5; do for c in 1 2 3 4 5 6 7 8 9 10 11; do
  [ -s ~/handover/h55/runs/hard-c$c-r$run.json ] && continue
  python3 hard55.py $c $run >> ~/handover/h55/runs/log-hard.txt 2>&1
  python3 - <<'PY'
import glob,json,os,time
h=glob.glob(os.path.expanduser("~/handover/h55/runs/hard-c*-r*.json")); ok=sum(json.load(open(f))["verdict"]=="pass" for f in h)
open(os.path.expanduser("~/handover/h55/STATUS.txt"),"w").write("time: %s AST\nstep: part 2: hard cases (11 cases x 5 runs)\nrequests done and passed: %d of 55 runs done, %d right\ncost today: see status.sh\nWAITING FOR CEO: no\n"%(time.strftime("%F %H:%M"),len(h),ok))
PY
done; done
echo finished > ~/handover/h55/runs/hard-done.txt
