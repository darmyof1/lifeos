#!/usr/bin/env python3
"""mk55.py <name> <port> : builds the scratch gateway ~/scratch55-<name> for the bus arm (handover 55). Scratch only, synthetic workspaces
(no live workspace, memory or session is copied), no Slack, own port, tools per src/policy.js. Wipes that scratch folder (first build only)."""
import json, os, shutil, sys, subprocess
NAME, PORT = sys.argv[1], int(sys.argv[2]); H = os.path.expanduser("~"); S = H + "/scratch55-" + NAME; SRC = H + "/work55/deploy/loop8/bus-plugin"
shutil.rmtree(S, ignore_errors=True); os.makedirs(S + "/gw/extensions"); os.makedirs(S + "/home")
c = json.load(open(H + "/loop1/state/openclaw.json"))   # read only, never printed
c.pop("channels", None); c.pop("bindings", None)
c["gateway"]["port"] = PORT; c["gateway"]["auth"]["token"] = "scratch55-" + os.urandom(6).hex()
pol = json.loads(subprocess.run(["node", "-e", "import('%s/src/policy.js').then(m=>console.log(JSON.stringify(m.toolPolicy())))" % SRC], capture_output=True, text=True, check=True).stdout)
c.setdefault("tools", {}).setdefault("agentToAgent", {})["enabled"] = False
c["tools"]["deny"] = pol["deny"]   # global as well as per agent: the host honours the global list
for k, v in c["agents"]["entries"].items():
    w = S + "/ws/" + k; v["workspace"] = w; os.makedirs(w + "/state"); os.makedirs(w + "/memory")
    if "agentDir" in v: v["agentDir"] = S + "/gw/agents/" + k + "/agent"; os.makedirs(v["agentDir"], exist_ok=True)
    open(w + "/IDENTITY.md", "w").write("# IDENTITY\nSynthetic scratch agent %s of LifeOS (handover 55 test).\n" % k)
    open(w + "/SOUL.md", "w").write("# SOUL\nPlain, short, honest answers. Synthetic scratch.\n")
    open(w + "/USER.md", "w").write("# USER\nThe CEO (synthetic test persona). Timezone AST.\n")
    if k in ("coo", "cos", "cho", "cfo", "clo"):
        shutil.copy(SRC + "/agent-files/" + k + "/AGENTS.md", w + "/AGENTS.md")
        t = v.setdefault("tools", {}); t["agentToAgent"] = pol["agentToAgent"]; t["alsoAllow"] = pol["alsoAllow"]; t["deny"] = pol["deny"]; t["fs"] = {"workspaceOnly": True}
    else: open(w + "/AGENTS.md", "w").write("# AGENTS.md - unused in this scratch\n")
c["plugins"]["entries"] = {k: v for k, v in c["plugins"]["entries"].items() if k not in ("ceo-ledger", "gate-plugin", "slack", "send-log")}
c["plugins"]["entries"]["event-bus"] = {"enabled": True}
d = S + "/gw/extensions/event-bus"; os.makedirs(d + "/node_modules")
for f in ("index.js", "openclaw.plugin.json", "package.json"): shutil.copy(SRC + "/" + f, d + "/" + f)
shutil.copytree(SRC + "/src", d + "/src"); os.symlink(H + "/.npm-global/lib/node_modules/openclaw", d + "/node_modules/openclaw")
json.dump(c, open(S + "/gw/openclaw.json", "w"), indent=1)
W = S + "/ws"; w = lambda a, f, t: open("%s/%s/state/%s" % (W, a, f), "w").write(t)
w("cos", "calendar-journal.md", "name | start | end | status | run ID | event ID | requested by | detail\nSEED - Review - 12012026-0001 | 2026-12-01 09:00 | 2026-12-01 10:00 | written | seed-run | seed-evt-01 | CEO\nSeed Conference | 2027-02-08 00:00 | 2027-02-11 00:00 | written | seed-run | seed-evt-04 | CEO | block=busy\n")
w("cfo", "budget.md", "# budget (synthetic seed)\n2026-10-22 | weekly grocery budget | standing | 150 DOP | run: seed-run | event: seed-evt-02\n")
w("cfo", "investments.md", "# investments (synthetic seed)\n"); w("cfo", "topics.md", "# topics\nfunds | investments.md | date, fund, kind, amount | 2026-11-01\n")
w("clo", "lifestyle.md", "# lifestyle (synthetic seed)\n2026-10-14 | Bird Feeder | paid purchase | 220 DOP | run: seed-run | event: seed-evt-03\n"); w("clo", "topics.md", "# topics\nlifestyle | lifestyle.md | date, what | 2026-11-01\n")
w("cho", "health-plan.md", "# health plan (synthetic seed)\n"); w("cho", "workout-tracker.md", "# workouts (synthetic seed)\n"); w("cho", "self-care-tracker.md", "# sleep (synthetic seed)\n")
w("cho", "topics.md", "# topics\nworkouts | workout-tracker.md | date, what, minutes | 2026-11-02\nsleep | self-care-tracker.md | date, hours | 2026-11-03\n")
shutil.rmtree(S + "/seed", ignore_errors=True)
for a in ("coo", "cos", "cho", "cfo", "clo"): shutil.copytree(W + "/" + a + "/state", S + "/seed/" + a)
print("built", NAME, PORT)
