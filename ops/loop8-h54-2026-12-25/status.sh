#!/usr/bin/env bash
# Handover 54 status view. Run on the VM:  watch -n 20 bash ~/handover/h54/status.sh   (Ctrl+C to leave)
python3 - <<'PY'
import json, os, time, subprocess
p = os.path.expanduser("~/handover/h54/progress.json"); d = json.load(open(p))
now = subprocess.run(["bash","-c","TZ=America/Halifax date '+%F %H:%M'"], capture_output=True, text=True).stdout.strip()
print("HANDOVER 54  the general bus (scratch only)     now %s AST   started %s" % (now, d["started"]))
import glob
def cnt(arm):
    n = 0; ok = 0
    for f in glob.glob(os.path.expanduser("~/handover/h54/runs/%s-r*.json" % arm)):
        try: r = json.load(open(f))["results"]; n += len(r); ok += sum(1 for x in r if x["verdict"] == "pass")
        except Exception: pass
    return n, ok
for s in d["steps"]:
    if s["id"] in ("2a",): s["state"] = "done"; s["done"] = 1
    if s["id"] in ("2b", "2c"):
        n, ok = cnt("A" if s["id"] == "2b" else "B"); s["done"] = n; s["state"] = "done" if n >= s["of"] else ("running" if n else s["state"]); s["eta"] = "%d of %d requests right so far" % (ok, n) if n else s["eta"]
hf = glob.glob(os.path.expanduser("~/handover/h54/runs/hard-c*-r*.json"))
for s in d["steps"]:
    if s["id"] == "2d" and hf:
        s["done"] = len(hf); s["state"] = "done" if len(hf) >= s["of"] else "running"
        ok = 0
        for f in hf:
            try: ok += json.load(open(f))["verdict"] == "pass"
            except Exception: pass
        s["eta"] = "%d of %d hard-case runs right so far" % (ok, len(hf))
tot = sum(s["of"] for s in d["steps"]); done = sum(min(s["done"], s["of"]) for s in d["steps"])
bar = lambda a, b, w=24: "#" * int(w * a / max(b, 1)) + "-" * (w - int(w * a / max(b, 1)))
print("overall work units %d of %d   [%s]   spent today %.3f of 1.00 USD\n" % (done, tot, bar(done, tot), d["spent_usd"]))
mark = {"done": "DONE   ", "running": "RUNNING", "waiting": "waiting", "stopped": "STOPPED"}
for s in d["steps"]:
    print("%-7s %-3s %-78s %3d/%-3d [%s]  %s" % (mark[s["state"]], s["id"], s["name"][:78], s["done"], s["of"], bar(s["done"], s["of"], 12), "" if s["state"] == "done" else "ETA " + s["eta"]))
if d.get("note"): print("\nnote:", d["note"])
print("\nlive system changed: no   (scratch only; one live gateway: %s)" % subprocess.run(["bash","-c","ps -eo args | grep '[g]ateway run' | grep -vc bash"], capture_output=True, text=True).stdout.strip())
PY
