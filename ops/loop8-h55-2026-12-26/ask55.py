#!/usr/bin/env python3
"""ask55.py <agent> <session-id> <message> : one explicit-session run on scratch 55b (no scoring). Prints tools and the reply."""
import json, os, subprocess, sys
H = os.path.expanduser("~"); S = H + "/scratch55-55b"; e = dict(os.environ)
for p in (H + "/loop1/env.sh", H + "/loop1/openai.env"):
    for l in open(p):
        l = l.strip()
        if l.startswith("export "): l = l[7:]
        if "=" in l and not l.startswith("#"): k, v = l.split("=", 1); e[k] = v.strip('"').strip("'")
e.update(OPENCLAW_STATE_DIR=S + "/gw", OPENCLAW_CONFIG_PATH=S + "/gw/openclaw.json", OPENCLAW_GATEWAY_PORT="18971", HOME=S + "/home", BUS_DB=S + "/bus.sqlite", BUS_WORKSPACES=S + "/ws", BUS_NOTIFY_RECORD=S + "/notices-sent.jsonl")
r = subprocess.run(["openclaw", "agent", "--agent", sys.argv[1], "--session-id", sys.argv[2], "--timeout", "120", "-m", sys.argv[3], "--json"], env=e, capture_output=True, text=True, timeout=150)
d = json.loads(r.stdout[r.stdout.index("{"):])
def find(o, k):
    if isinstance(o, dict):
        if k in o: return o
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            x = find(v, k)
            if x: return x
a = find(d, "terminalReply") or {}
print("TOOLS", a.get("toolSummary", {}).get("tools")); print("REPLY", a.get("terminalReply", {}).get("text", "")[:600])
