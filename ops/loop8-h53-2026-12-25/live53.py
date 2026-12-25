#!/usr/bin/env python3
"""Live tests (explicit-session CLI route, synthetic test-cushion10/11/12). Prints counts and yes/no only; reply text is never printed."""
import json, os, re, subprocess, time, collections
H = os.path.expanduser("~"); W = H + "/loop1/workspaces/"
env = dict(os.environ)
for p in (H + "/loop1/env.sh", H + "/loop1/openai.env"):
    for l in open(p):
        l = l.strip()
        if l.startswith("export "): l = l[7:]
        if "=" in l and not l.startswith("#"): k, v = l.split("=", 1); env[k] = v.strip('"').strip("'")
cost = 0.0
def find(o, k):
    if isinstance(o, dict):
        if k in o: return o
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            x = find(v, k)
            if x: return x
def run(agent, sid, msg):
    global cost
    r = subprocess.run(["openclaw", "agent", "--agent", agent, "--session-id", sid, "--timeout", "285", "-m", msg, "--json"], env=env, capture_output=True, text=True, timeout=295)
    try: d = json.loads(r.stdout[r.stdout.index("{"):])
    except Exception: return ""
    cost += (((find(d, "agentMeta") or {}).get("agentMeta", {}).get("usage", {}).get("cost", {})) or {}).get("total") or 0
    return ((find(d, "terminalReply") or {}).get("terminalReply", {}) or {}).get("text", "")
def snap():
    out = {}
    for a in ("coo", "cos", "cho", "cfo", "clo"):
        d = W + a + "/state/"
        for f in os.listdir(d):
            if os.path.isfile(d + f): out[a + "/" + f] = open(d + f, errors="replace").read().rstrip("\n").split("\n")
    return out
def older_changed(b):
    a = snap(); return [k for k, v in b.items() if a.get(k, [])[:len(v)] != v]
def st(l): f = [x.strip() for x in l.split("|")]; return f[2].lower() if len(f) > 2 else ("paid" if re.search(r"(?i)\bpaid\b", l) else "planned")
def cfo_lines(item): return [l for l in open(W + "cfo/state/budget.md", errors="replace").read().split("\n") if item in l]
def wait(item, status):
    end = time.time() + 120; time.sleep(5)
    while time.time() < end and not any(st(l) == status for l in cfo_lines(item)): time.sleep(4)
    time.sleep(8)
def sendlog():
    c = collections.Counter(); n = 0
    for l in open(W + "coo/state/send-log-2026-12.md", errors="replace"):
        if l[:16] < T0: continue
        m = re.search(r"\| send \| (\w+ -> \w+) \|[^|]*\| (\w+)", l)
        if m: c[m.group(1) + " " + m.group(2)] += 1
    return dict(c)
T0 = time.strftime("%F %H:%M", time.gmtime(time.time() - 4 * 3600))
b0 = snap()
for n, item in enumerate(("test-cushion10", "test-cushion11", "test-cushion12"), 1):
    b = snap(); rid = "loop53-live-%d" % n
    run("clo", rid + "a", "I plan to buy a %s for 450 on Friday." % item); wait(item, "planned")
    run("clo", rid + "b", "I paid 470 for the %s." % item); wait(item, "paid")
    rep = run("cfo", rid + "c", "How much have I spent on %s?" % item)
    ls = cfo_lines(item)
    print("pair %d %s: CFO planned lines %d, paid lines %d | spent answer holds 470: %s, holds 450 as spent: n/a | older lines changed: %d | %s AST" % (
        n, item, sum(st(l) == "planned" for l in ls), sum(st(l) == "paid" for l in ls), "yes" if "470" in rep else "no", len(older_changed(b)), time.strftime("%H:%M", time.gmtime(time.time() - 4 * 3600))), flush=True)
print("send log since", T0, "(by sender -> receiver and status):", sendlog())
print("older lines changed in the whole live test: %d files" % len(older_changed(b0)), "| cost", round(cost, 4), "USD", flush=True)
