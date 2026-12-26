#!/usr/bin/env bash
# spike-up.sh : scratch gateway "54s" on port 18960 with the throwaway spike plugin (no Slack).
cd ~/handover/h54
bash gw48.sh 54s 18960 stop 2>/dev/null; sleep 2
bash mk-scratch.sh 54s 18960 0 1
S=$HOME/scratch37-54s
python3 - "$S" <<'PY'
import json, os, shutil, sys
S = sys.argv[1]; p = S + "/gw/openclaw.json"; c = json.load(open(p))
c["plugins"]["entries"]["bus-spike"] = {"enabled": True}
d = S + "/gw/extensions/bus-spike"; os.makedirs(d + "/node_modules", exist_ok=True)
for f in ("index.js", "openclaw.plugin.json", "package.json"): shutil.copy(os.path.expanduser("~/handover/h54/spike/" + f), d + "/" + f)
if not os.path.exists(d + "/node_modules/openclaw"): os.symlink(os.path.expanduser("~/.npm-global/lib/node_modules/openclaw"), d + "/node_modules/openclaw")
for k, v in c["agents"]["entries"].items():
    t = v.setdefault("tools", {}); t["alsoAllow"] = sorted(set(t.get("alsoAllow", []) + ["spike_who", "spike_store", "spike_wake"]))
json.dump(c, open(p, "w"), indent=1)
PY
export SPIKE_DB=$S/spike.sqlite
bash gw48.sh 54s 18960 start | tail -1
