#!/usr/bin/env bash
# Handover 56 status view. Run on the VM:  watch -n 20 bash ~/handover/h56/status.sh   (Ctrl+C to leave)
echo "HANDOVER 56  bus step 1, Part 1 (scratch only)   now $(TZ=America/Halifax date '+%F %H:%M') AST"; echo
cat ~/handover/h56/STATUS.txt 2>/dev/null; echo
python3 - <<'PY'
import glob, json, os
R = os.path.expanduser("~/handover/h56/runs")
for f in sorted(glob.glob(R + "/old10base-r*.json")) + sorted(glob.glob(R + "/purchases-r*.json")) + sorted(glob.glob(R + "/old10-r*.json")):
    try: r = json.load(open(f))["results"]
    except Exception: continue
    n = 15 if "purchases" in f else 10
    print("%-16s %2d of %d done, %2d right" % (os.path.basename(f)[:-5], len(r), n, sum(x["verdict"] == "pass" for x in r)))
h = glob.glob(R + "/hard-c*-r*.json"); ok = sum(1 for f in h if json.load(open(f))["verdict"] == "pass")
print("hard cases       %d of 20 runs done, %d right" % (len(h), ok))
try: print("spent so far     %.3f USD" % json.load(open(os.path.expanduser("~/handover/h56/progress.json")))["spent_usd"])
except Exception: pass
PY
echo; echo "live system changed: no   (one live gateway: $(ps -eo args | grep '[g]ateway run' | grep -vc bash))"
