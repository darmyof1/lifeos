#!/usr/bin/env bash
# Handover 55 status view. Run on the VM:  watch -n 20 bash ~/handover/h55/status.sh   (Ctrl+C to leave)
echo "HANDOVER 55  general bus round 2 (scratch only)   now $(TZ=America/Halifax date '+%F %H:%M') AST"; echo
cat ~/handover/h55/STATUS.txt 2>/dev/null; echo
python3 - <<'PY'
import glob, json, os
R = os.path.expanduser("~/handover/h55/runs")
for f in sorted(glob.glob(R + "/B-r*.json")) + sorted(glob.glob(R + "/devB-r*.json")):
    try: r = json.load(open(f))["results"]
    except Exception: continue
    print("%-12s %2d of 40 done, %2d right" % (os.path.basename(f)[:-5], len(r), sum(x["verdict"] == "pass" for x in r)))
h = glob.glob(R + "/hard-c*-r*.json"); ok = sum(1 for f in h if json.load(open(f))["verdict"] == "pass")
print("hard cases   %d of 55 runs done, %d right" % (len(h), ok))
try: print("spent today  %.3f of 1.00 USD" % json.load(open(os.path.expanduser("~/handover/h55/progress.json")))["spent_today"])
except Exception: pass
PY
echo; echo "live system changed: no   (one live gateway: $(ps -eo args | grep '[g]ateway run' | grep -vc bash))"
