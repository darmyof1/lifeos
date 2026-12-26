#!/usr/bin/env python3
"""ask.py <scratch-name> <port> <agent> <session-id> <message> : one explicit-session CLI run on a scratch gateway; prints tools, cost, reply (synthetic only)."""
import json, os, subprocess, sys
name, port, agent, sid, msg = sys.argv[1:6]
H = os.path.expanduser("~"); S = H + "/scratch37-" + name
env = dict(os.environ)
for p in (H + "/loop1/env.sh", H + "/loop1/openai.env"):
    for l in open(p):
        l = l.strip()
        if l.startswith("export "): l = l[7:]
        if "=" in l and not l.startswith("#"): k, v = l.split("=", 1); env[k] = v.strip('"').strip("'")
env.update(OPENCLAW_STATE_DIR=S + "/gw", OPENCLAW_CONFIG_PATH=S + "/gw/openclaw.json", OPENCLAW_GATEWAY_PORT=port, HOME=S + "/home", SPIKE_DB=S + "/spike.sqlite")
r = subprocess.run(["openclaw", "agent", "--agent", agent, "--session-key", sid, "--timeout", "200", "-m", msg, "--json"], env=env, capture_output=True, text=True, timeout=240)
try: d = json.loads(r.stdout[r.stdout.index("{"):])
except Exception: print("rc", r.returncode, "unparsed"); sys.exit(2)
def find(o, k):
    if isinstance(o, dict):
        if k in o: return o
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            x = find(v, k)
            if x: return x
a = find(d, "terminalReply") or {}; u = (find(d, "agentMeta") or {}).get("agentMeta", {}).get("usage", {})
print("TOOLS", a.get("toolSummary", {}).get("tools"), "COST", (u.get("cost", {}) or {}).get("total"))
print("REPLY:", a.get("terminalReply", {}).get("text", ""))
