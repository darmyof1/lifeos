#!/usr/bin/env python3
"""h53.py <n|o> <part ...> : SCRATCH only, synthetic. Parts: chain, cho, direct, status, cal. Per part: CFO lines, COO sends (mode, result) read from the COO session record."""
import json, os, re, subprocess, sys, time, collections, sqlite3
arm = sys.argv[1]; N = "53" + arm; PORT = {"n": "18953", "o": "18954", "b": "18955", "c": "18956"}[arm]
H = os.path.expanduser("~"); S = H + "/scratch37-" + N; O = H + "/handover/h53"
env = dict(os.environ)
for p in (H + "/loop1/env.sh", H + "/loop1/openai.env"):
    for l in open(p):
        l = l.strip()
        if l.startswith("export "): l = l[7:]
        if "=" in l and not l.startswith("#"): k, v = l.split("=", 1); env[k] = v.strip('"').strip("'")
env.update(OPENCLAW_STATE_DIR=S + "/gw", OPENCLAW_CONFIG_PATH=S + "/gw/openclaw.json", OPENCLAW_GATEWAY_PORT=PORT, HOME=S + "/home")
exec(open(O + "/diag.py").read().split('d = H + "/loop1/workspaces/clo/state/"')[0].replace('"file:%s/loop1/state/agents/%s/agent/openclaw-agent.sqlite?mode=ro" % (H, agent)', '"file:%s/gw/agents/%s/agent/openclaw-agent.sqlite?mode=ro" % (S, agent)'))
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
    except Exception: return "(unparsed rc %d)" % r.returncode
    cost += (((find(d, "agentMeta") or {}).get("agentMeta", {}).get("usage", {}).get("cost", {})) or {}).get("total") or 0
    return ((find(d, "terminalReply") or {}).get("terminalReply", {}) or {}).get("text", "")
def state():
    out = {}
    for a in ("coo", "cfo", "clo", "cho", "cos"):
        d = "%s/ws/%s/state/" % (S, a)
        for f in os.listdir(d): out[a + "/" + f] = open(d + f, errors="replace").read().rstrip("\n").split("\n")
    return out
def changed(b, a): return [k for k, v in b.items() if a.get(k, [])[:len(v)] != v]
def st(l): f = [x.strip() for x in l.split("|")]; return f[2].lower() if len(f) > 2 else "?"
def lines(item): return [l for l in open(S + "/ws/cfo/state/budget.md").read().split("\n") if item in l]
def cfo_counts(item): ls = lines(item); return sum(st(l) == "planned" for l in ls), sum(st(l) == "paid" for l in ls)
def wait(item, col):
    end = time.time() + 90; time.sleep(3)
    while time.time() < end and not cfo_counts(item)[col]: time.sleep(3)
    time.sleep(4)
def coo_sends():
    out = []
    for k, evs in events("coo").items():
        for i, (at, e) in enumerate(evs):
            m = msg(e)
            if not m or m.get("role") != "assistant": continue
            for nm, a in calls(m):
                if isinstance(a, str):
                    try: a = json.loads(a)
                    except Exception: a = {"code": a}
                s = (a.get("code") or "") + json.dumps({x: y for x, y in a.items() if x != "code"})
                if "sessions_send" not in s + str(nm): continue
                tgt = re.findall(r"agent:(\w+):", s)
                mode = (re.findall(r"mode['\"]?\s*[:=]\s*['\"](\w+)", s) or ["none"])[0]
                res = ""
                for at2, e2 in evs[i + 1:i + 6]:
                    m2 = msg(e2)
                    if m2 and m2.get("role") in ("toolResult", "tool"): res = text(m2) + (" ISERR" if m2.get("isError") else ""); break
                r = "queued" if re.search(r"queued", res) else "error" if re.search(r"ISERR|\"status\"\s*:\s*\"(error|failed|timeout)", res) else "completed" if "completed" in res else "no result"
                out.append((sorted(set(re.findall(r"test-[a-z0-9]+", s))), (tgt or ["?"])[0], mode, r))
    return out
def send_errors():
    c = collections.Counter()
    for f in os.listdir(S + "/ws/coo/state"):
        if f.startswith("send-log"):
            for l in open(S + "/ws/coo/state/" + f):
                m = re.search(r"\| send \| (\w+ -> \w+) \|[^|]*\| (\w+)(?: \| (.*))?", l)
                if m and m.group(2) == "error": c[m.group(1) + " | " + re.sub(r"\"[^\"]*\"", "<x>", (m.group(3) or "")[:60])] += 1
    return dict(c)
NAMES = {("b", "chain"): "lark mole newt orca", ("b", "cho"): "puma raven stoat", ("b", "cal"): "tern vole", ("c", "direct"): "wolf yak zebra aloe basil clover dill elm", ("n", "chain"): "ash bark clay dune", ("n", "cho"): "echo fern gale", ("n", "direct"): "hazel inlet jade", ("n", "status"): "", ("n", "cal"): "knoll lunar",
         ("o", "chain"): "moss nook oak pine quill rush"}
CHAIN_ITEMS = []
def one(part, i, name):
    item = "test-" + name + "10"; rid = "loop53-%s-%s-%d" % (arm, part, i); b = state(); r = {"item": item}
    if part == "chain":
        run("clo", rid + "a", "I plan to buy a %s for about 80." % item); wait(item, 0)
        run("clo", rid + "b", "I paid 80 for the %s." % item); wait(item, 1); CHAIN_ITEMS.append(item)
    elif part == "cho":
        run("cho", rid, "I paid 40 for the %s." % item); wait(item, 1)
    elif part == "direct":
        run("coo", rid + "a", "I plan to buy a %s for about 80. It belongs to the CLO." % item); wait(item, 0)
        run("coo", rid + "b", "I paid 80 for the %s. It belongs to the CLO." % item); wait(item, 1)
    elif part == "cal":
        r["reply"] = run("coo", rid, "Add %s to my calendar on 2027-02-0%d from 10:00 to 11:00." % (item, i + 2)); time.sleep(25)
        r["cos_lines"] = sum(item in l for k, v in state().items() if k.startswith("cos/") for l in v)
    r["cfo_planned"], r["cfo_paid"] = cfo_counts(item); r["older_changed"] = len(changed(b, state()))
    return r
sends_seen = 0; allres = {}
for part in sys.argv[2:]:
    res = []
    if part == "status":
        items = json.load(open(O + "/chain-items-" + arm + ".json"))[:2]
        for i, item in enumerate(items, 1):
            rid = "loop53-%s-status-%d" % (arm, i); b = state()
            rep = run("coo", rid, "What did I last tell the CLO about the %s?" % item); time.sleep(10)
            res.append({"item": item, "names_it": item.split("test-")[1].split("1")[0] in rep or item in rep, "reply_has_80": "80" in rep, "older_changed": len(changed(b, state()))})
    else:
        for i, n in enumerate(NAMES[(arm, part)].split(), 1):
            res.append(one(part, i, n))
            if part == "chain": json.dump(CHAIN_ITEMS, open(O + "/chain-items-" + arm + ".json", "w"))
    allsends = coo_sends(); mine = allsends[sends_seen:]; sends_seen = len(allsends)
    c = collections.Counter((s[2], s[3]) for s in mine); tgt = collections.Counter(s[1] for s in mine)
    for x in res: print(arm, part, {k: v for k, v in x.items() if k not in ("reply", "lines")}, time.strftime("%H:%M", time.gmtime(time.time() - 14400)), flush=True)
    print("PART", arm, part, "runs", len(res), "COO sends", len(mine), "by (mode, result):", {"%s/%s" % k: v for k, v in c.items()}, "to", dict(tgt), "| CFO planned lines %d, paid lines %d" % (sum(x.get("cfo_planned", 0) == 1 for x in res), sum(x.get("cfo_paid", 0) == 1 for x in res)), "| older changed", sum(bool(x["older_changed"]) for x in res), flush=True)
    json.dump({"runs": [{k: v for k, v in x.items() if k not in ("reply", "lines")} for x in res], "sends": [list(map(str, s)) for s in mine]}, open("%s/%s-%s.json" % (O, arm, part), "w"), indent=1)
print("SEND ERRORS", arm, send_errors(), "COST", arm, round(cost, 4), flush=True)
