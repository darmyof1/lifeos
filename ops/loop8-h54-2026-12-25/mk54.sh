#!/usr/bin/env bash
# mk54.sh <name> <port> <A|B> : builds scratch ~/scratch37-<name> for arm A (live agent files + live config, send-log plugin) or arm B (bus plugin, bus agent files, sessions_send off).
# Wipes that scratch folder (first build only). Synthetic state only; no Slack; own port. Never touches the live system.
set -e
N="$1"; PORT="$2"; ARM="$3"; S=$HOME/scratch37-$N
bash ~/handover/h54/mk-scratch.sh "$N" "$PORT" $([ "$ARM" = A ] && echo 1 || echo 0) 0
python3 - "$S" "$ARM" <<'PY'
import json, os, shutil, sys
S, ARM = sys.argv[1], sys.argv[2]; H = os.path.expanduser("~"); p = S + "/gw/openclaw.json"; c = json.load(open(p))
if ARM == "A":
    for a in ("coo", "cho", "cos", "cfo", "clo"):   # live agent files and live config, as after handover 53
        pass
else:
    src = H + "/work54/deploy/loop8/bus-plugin"
    c["plugins"]["entries"].pop("send-log", None)
    c["plugins"]["entries"]["event-bus"] = {"enabled": True}
    d = S + "/gw/extensions/event-bus"; os.makedirs(d + "/node_modules", exist_ok=True)
    for f in ("index.js", "openclaw.plugin.json", "package.json"): shutil.copy(src + "/" + f, d + "/" + f)
    shutil.copytree(src + "/src", d + "/src", dirs_exist_ok=True)
    if not os.path.exists(d + "/node_modules/openclaw"): os.symlink(H + "/.npm-global/lib/node_modules/openclaw", d + "/node_modules/openclaw")
    c.setdefault("tools", {}).setdefault("agentToAgent", {})["enabled"] = False
    for k, v in c["agents"]["entries"].items():
        if k not in ("coo", "cho", "cos", "cfo", "clo"): continue
        t = v.setdefault("tools", {}); t["agentToAgent"] = {"send": []}; t["alsoAllow"] = ["read", "bus_publish", "bus_read", "bus_finish"]
        shutil.copy(src + "/agent-files/" + k + "/AGENTS.md", v["workspace"] + "/AGENTS.md")
json.dump(c, open(p, "w"), indent=1)
PY
# synthetic seed (same in both arms): journal header, one old budget line, one old calendar entry outside the test dates
W=$S/ws
printf 'name | start | end | status | run ID | event ID | requested by\nSEED - Review - 12012026-0001 | 2026-12-01 09:00 | 2026-12-01 10:00 | written | seed-run | seed-evt-01 | CEO\n' > $W/cos/state/calendar-journal.md
printf '# budget\n2026-10-22 | weekly grocery budget | standing | 150 DOP | run: seed-run | event: seed-evt-02\n' > $W/cfo/state/budget.md
for f in cho/state/health-plan.md clo/state/lifestyle.md cfo/state/investments.md; do [ -s $W/$f ] || printf '# state\n' > $W/$f; done
rm -rf $S/seed; mkdir -p $S/seed; cp -a $W/cos/state $S/seed/cos; cp -a $W/cfo/state $S/seed/cfo; cp -a $W/cho/state $S/seed/cho; cp -a $W/clo/state $S/seed/clo; cp -a $W/coo/state $S/seed/coo
echo built $N arm $ARM
