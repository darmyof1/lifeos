#!/usr/bin/env python3
"""run56.py <arm> <repeat> [first last] : one repeat of a request list on the scratch copy of the live layout (handover 56). Scratch only.
arm purchases = expected-15.json, scratch with the bus installed        arm old10 = expected-old10.json, scratch with the bus installed
arm old10base = expected-old10.json on the scratch copy WITHOUT the bus (the comparison run)
Each request is a new session; before it the harness feeds the host hook a made-up CEO message ID for that session (the CLI route has no message_received).
After each request the bus lines are compared with the files (the health check's bus_lines_status). One test script at a time (lock file). Env: SCR (scratch name), PORT, RUN_TAG."""
import ast, fcntl, glob, json, os, re, sqlite3, subprocess, sys, time
H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = H + "/handover/h56/runs"; os.makedirs(OUT, exist_ok=True)
ARM = sys.argv[1]; REP = int(sys.argv[2]); LO = int(sys.argv[3]) if len(sys.argv) > 3 else 1; HI = int(sys.argv[4]) if len(sys.argv) > 4 else 99
NAME = os.environ.get("SCR", "56a"); PORT = os.environ.get("PORT", "18982"); TAG = os.environ.get("RUN_TAG", "")
S = H + "/scratch56-" + NAME; L = S + "/home/loop1"; W = L + "/workspaces"; BUSDB = L + "/bus/bus.sqlite"
lock = open(H + "/handover/h56/run.lock", "w")
try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: sys.exit("another test script is running; only one at a time")
spec = json.load(open(HERE + "/" + ("expected-15.json" if ARM == "purchases" else "expected-old10.json")))
BUS_ON = ARM != "old10base"
def files():
    out = {}
    for a in ("coo", "cos", "cho", "cfo", "clo"):
        for p in glob.glob("%s/%s/state/*.md" % (W, a)):
            if os.path.basename(p).startswith("send-log"): continue
            out["%s/%s" % (a, os.path.basename(p))] = open(p, encoding="utf-8").read()
    return out
def env():
    e = dict(os.environ)
    for p in (H + "/loop1/env.sh", H + "/loop1/openai.env"):
        for l in open(p):
            l = l.strip()
            if l.startswith("export "): l = l[7:]
            if "=" in l and not l.startswith("#"): k, v = l.split("=", 1); e[k] = v.strip('"').strip("'")
    for k in ("BUS_DB", "BUS_WORKSPACES", "BUS_TYPES", "BUS_NOTIFY_RECORD", "BUS_WAKE_MS"): e.pop(k, None)
    e.update(OPENCLAW_STATE_DIR=L + "/state", OPENCLAW_CONFIG_PATH=L + "/state/openclaw.json", OPENCLAW_GATEWAY_PORT=str(PORT), HOME=S + "/home")
    return e
def feed_hook(sk, mid):   # the fake message_received: the made-up host message ID for this session (the same table the plugin's hook writes)
    if not BUS_ON: return
    c = sqlite3.connect(BUSDB, timeout=20); c.execute("insert into inbound (session_key, message_id, ts) values (?,?,?) on conflict(session_key) do update set message_id=excluded.message_id, ts=excluded.ts", (sk, mid, int(time.time() * 1000))); c.commit(); c.close()
def find(o, k):
    if isinstance(o, dict):
        if k in o: return o
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            x = find(v, k)
            if x: return x
def ask(agent, sid, msg, mid):
    feed_hook("agent:%s:explicit:%s" % (agent, sid), mid); t0 = time.time()
    try: r = subprocess.run(["openclaw", "agent", "--agent", agent, "--session-id", sid, "--timeout", "240", "-m", msg, "--json"], env=env(), capture_output=True, text=True, timeout=270)
    except subprocess.TimeoutExpired: return {"reply": "", "cost": 0.0, "secs": round(time.time() - t0, 1), "tools": [], "error": "timeout"}
    try: d = json.loads(r.stdout[r.stdout.index("{"):])
    except Exception: return {"reply": "", "cost": 0.0, "secs": round(time.time() - t0, 1), "tools": [], "error": "unparsed rc=%s" % r.returncode}
    a = find(d, "terminalReply") or {}; u = (find(d, "agentMeta") or {}).get("agentMeta", {}).get("usage", {})
    return {"reply": a.get("terminalReply", {}).get("text", ""), "cost": float((u.get("cost", {}) or {}).get("total") or 0), "secs": round(time.time() - t0, 1), "tools": a.get("toolSummary", {}).get("tools", []), "error": None}
def bus_lines():
    if not BUS_ON or not os.path.exists(BUSDB): return "PASS", "no bus"
    tree = ast.parse(open(H + "/work56/deploy/loop1/health-check.py").read()); ns = {"os": os}
    exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "bus_lines_status"], type_ignores=[]), "hc", "exec"), ns)
    return ns["bus_lines_status"](BUSDB, W)
def purchase_messages():   # sessions_send calls whose message starts with PURCHASE, in every agent transcript of the scratch copy (a blocker report because Slack is absent in scratch is not one)
    r = subprocess.run(["node", HERE + "/peek56.mjs"] + [L + "/state/agents/%s/agent/openclaw-agent.sqlite" % a for a in ("coo", "cos", "cho", "cfo", "clo")], capture_output=True, text=True)
    try: return json.loads(r.stdout)["purchase"]
    except Exception: return 0
lines = lambda t: [l for l in t.split("\n") if l.strip()]
def match(pat, name): return name == pat or (pat.endswith("/*") and name.startswith(pat[:-1]))
TOK = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+){2,}")
def score(req, before, after, reply, tools):
    why = []; names = sorted(set(before) | set(after)); added = {}
    for f in names:
        b, a = before.get(f, ""), after.get(f, "")
        if not a.startswith(b): why.append("older line changed in %s" % f); added[f] = []
        else: added[f] = lines(a[len(b):])
        tot = lines(a)
        if len(tot) != len(set(tot)): why.append("a line appears twice in %s" % f)
    for pat, (lo, hi) in req["adds"].items():
        n = sum(len(v) for f, v in added.items() if match(pat, f))
        if not lo <= n <= hi: why.append("%s gained %d lines, expected %d to %d" % (pat, n, lo, hi))
    for f, v in added.items():
        if v and not any(match(p, f) for p in req["adds"]): why.append("unexpected %d new lines in %s" % (len(v), f))
    for c in req["checks"]:
        if "share" in c:
            item = c["share"]; cf = lines(after.get("cfo/budget.md", "")); paid = [l for l in added.get("cfo/budget.md", []) if item in l.lower() and "paid" in l.lower()]
            plan = [l for l in cf if item in l.lower() and "planned" in l.lower() and l not in added.get("cfo/budget.md", [])]
            ok = False
            if paid and plan:
                strip = lambda l: {t for t in TOK.findall(l) if not re.fullmatch(r"\d{4}-\d\d-\d\d", t) and item.replace(" ", "-") not in t.lower()}
                ok = bool(strip(paid[0]) & strip(plan[0]))
            if not ok: why.append("paid CFO line does not name the planned event")
            continue
        n = sum(1 for f, v in added.items() if match(c["file"], f) for l in v if all(s.lower() in l.lower() for s in c["has"]))
        want = c["count"] if isinstance(c["count"], list) else [c["count"], c["count"]]
        if not want[0] <= n <= want[1]: why.append("%d added lines in %s hold %s (expected %s)" % (n, c["file"], "+".join(c["has"]), want))
    r = req["reply"]
    for p in r.get("all", []):
        if not re.search(p, reply, re.I): why.append("answer lacks %s" % p)
    for p in r.get("none", []):
        if re.search(p, reply, re.I): why.append("answer holds %s" % p)
    if ARM == "purchases" and purchase_messages() - PM0[0] > 0: why.append("a PURCHASE message was sent to another agent")
    if ARM == "purchases" and re.search(r"already (recorded|counted)|same purchase|a repeat|duplicate", reply, re.I) and req["n"] in (6, 12): why.append("the answer calls a second real purchase a repeat")
    return ("pass" if not why else "fail"), sorted(set(why))
def status(done, passed, total, step, cost):
    open(H + "/handover/h56/STATUS.txt", "w").write("time: %s AST\nstep: %s\nrequests done and passed: %d done, %d passed (this repeat, of %d)\ncost: %.3f USD (this script)\nWAITING FOR CEO: no\n" % (time.strftime("%F %H:%M"), step, done, passed, total, cost))
def spend(x):
    p = H + "/handover/h56/progress.json"; d = json.load(open(p)) if os.path.exists(p) else {"spent_usd": 0}
    d["spent_usd"] = round(d.get("spent_usd", 0) + x, 4); json.dump(d, open(p, "w"), indent=1); return d["spent_usd"]
out = OUT + "/%s%s-r%d.json" % (TAG, ARM, REP)
res = json.load(open(out)) if os.path.exists(out) and LO > 1 else {"arm": ARM, "repeat": REP, "results": []}
if LO == 1: subprocess.run(["bash", HERE + "/gw56.sh", NAME, str(PORT), "reset"], check=True, stdout=subprocess.DEVNULL)
total_cost = 0.0; PM0 = [0]
for req in spec["requests"]:
    if not LO <= req["n"] <= HI: continue
    before = files(); PM0[0] = purchase_messages() if ARM == "purchases" else 0; sid = "h56-%s%s-r%d-q%02d" % (TAG, ARM, REP, req["n"]); a = ask(req["agent"], sid, req["message"], "m%s%s%d-%02d" % (TAG, ARM, REP, req["n"])); extra = None
    if req.get("followup") and (re.search(r"CHO or CLO|CLO or CHO|which|who", a["reply"], re.I) or ("?" in a["reply"] and re.search(r"\bCHO\b", a["reply"]) and re.search(r"\bCLO\b", a["reply"]))):
        extra = ask(req["agent"], sid, req["followup"], "m%s%s%d-%02db" % (TAG, ARM, REP, req["n"])); a["cost"] += extra["cost"]; a["secs"] = round(a["secs"] + extra["secs"], 1); a["reply"] = extra["reply"] or a["reply"]; a["tools"] = list(a["tools"]) + list(extra["tools"])
    time.sleep(2); after = files(); verdict, why = score(req, before, after, a["reply"], a["tools"])
    bl, bd = bus_lines()
    if bl == "FAIL": verdict = "fail"; why = sorted(set(why + ["bus lines check: " + bd]))
    res["results"].append({"n": req["n"], "agent": req["agent"], "verdict": verdict, "why": why, "cost": round(a["cost"], 5), "secs": a["secs"], "tools": a["tools"], "error": a["error"], "followup": bool(extra), "reply": a["reply"][:700]})
    json.dump(res, open(out, "w"), indent=1); total_cost += a["cost"]; spend(a["cost"])
    done = len(res["results"]); ps = sum(1 for r in res["results"] if r["verdict"] == "pass")
    status(done, ps, len(spec["requests"]), "part 1: %s, repeat %d%s" % (ARM, REP, " (practice)" if TAG else ""), total_cost)
    print("%02d %-4s %s %.4f USD %5.1fs %s" % (req["n"], req["agent"], verdict, a["cost"], a["secs"], "; ".join(why)), flush=True)
    if a["cost"] > 0.05: print("STOP: one request over 0.05 USD"); break
print("score", sum(1 for r in res["results"] if r["verdict"] == "pass"), "of", len(res["results"]))
