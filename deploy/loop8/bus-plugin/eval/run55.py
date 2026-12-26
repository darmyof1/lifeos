#!/usr/bin/env python3
"""run55.py <repeat> [first last] : the 40 requests of expected-40.json on a fresh scratch state (bus arm, scratch 55b), scored from the files.
Each request is a new session; before it the harness feeds the host hook a fake CEO message with a made-up ID for that session.
One test script at a time (lock file). Scratch only (handover 55)."""
import fcntl, glob, json, os, re, sqlite3, subprocess, sys, time
H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = H + "/handover/h55/runs"; os.makedirs(OUT, exist_ok=True)
REP = int(sys.argv[1]); LO = int(sys.argv[2]) if len(sys.argv) > 2 else 1; HI = int(sys.argv[3]) if len(sys.argv) > 3 else 40
NAME, PORT = "55b", 18971; S = H + "/scratch55-" + NAME; W = S + "/ws"; TAG = os.environ.get("RUN_TAG", "")
lock = open(H + "/handover/h55/run.lock", "w")
try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: sys.exit("another test script is running; only one at a time")
spec = json.load(open(HERE + "/expected-40.json"))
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
    e.update(OPENCLAW_STATE_DIR=S + "/gw", OPENCLAW_CONFIG_PATH=S + "/gw/openclaw.json", OPENCLAW_GATEWAY_PORT=str(PORT), HOME=S + "/home", BUS_DB=S + "/bus.sqlite", BUS_WORKSPACES=W, BUS_NOTIFY_RECORD=S + "/notices-sent.jsonl")
    return e
def feed_hook(sk, mid):   # the fake message_received: stores the made-up host message ID for this session (same table the plugin's hook writes)
    c = sqlite3.connect(S + "/bus.sqlite", timeout=20); c.execute("insert into inbound (session_key, message_id, ts) values (?,?,?) on conflict(session_key) do update set message_id=excluded.message_id, ts=excluded.ts", (sk, mid, int(time.time() * 1000))); c.commit(); c.close()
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
lines = lambda t: [l for l in t.split("\n") if l.strip()]
def match(pat, name): return name == pat or (pat.endswith("/*") and name.startswith(pat[:-1]))
TOK = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+){2,}")
def score(req, before, after, reply):
    why = []; names = sorted(set(before) | set(after))
    added = {}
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
    for k, ps in r.get("line_all", {}).items():
        for l in [x for x in reply.split("\n") if k in x.lower()]:
            for p in ps:
                if not re.search(p, l, re.I): why.append("answer line for %s lacks %s" % (k, p))
    for k, ps in r.get("line_none", {}).items():
        for l in [x for x in reply.split("\n") if k in x.lower()]:
            for p in ps:
                if re.search(p, l, re.I): why.append("answer line for %s holds %s" % (k, p))
    return ("pass" if not why else "fail"), sorted(set(why))
def status(done, passed, total, cost_today, step):
    open(H + "/handover/h55/STATUS.txt", "w").write("time: %s AST\nstep: %s\nrequests done and passed: %d done, %d passed (this repeat, of %d)\ncost today: %.3f USD\nWAITING FOR CEO: no\n" % (time.strftime("%F %H:%M"), step, done, passed, total, cost_today))
def spend(x):
    p = H + "/handover/h55/progress.json"; d = json.load(open(p)) if os.path.exists(p) else {"spent_usd": 0, "spent_by_day": {}}
    day = time.strftime("%Y-%m-%d"); d["spent_usd"] = round(d.get("spent_usd", 0) + x, 4); b = d.setdefault("spent_by_day", {}); b[day] = round(b.get(day, 0) + x, 4); d["spent_today"] = b[day]; json.dump(d, open(p, "w"), indent=1); return b[day]
out = OUT + "/%sB-r%d.json" % (TAG, REP)
res = json.load(open(out)) if os.path.exists(out) and LO > 1 else {"arm": "B", "repeat": REP, "results": []}
if LO == 1: subprocess.run(["bash", HERE + "/gw55.sh", NAME, str(PORT), "reset"], check=True, stdout=subprocess.DEVNULL)
for req in spec["requests"]:
    if not LO <= req["n"] <= HI: continue
    before = files(); sid = "h55-%sr%d-q%02d" % (TAG, REP, req["n"]); a = ask(req["agent"], sid, req["message"], "m%s%d-%02d" % (TAG, REP, req["n"])); extra = None
    if req["n"] == 14 and re.search(r"CHO or CLO|CLO or CHO", a["reply"]):
        extra = ask(req["agent"], sid, "CLO", "m%s%d-%02db" % (TAG, REP, req["n"])); a["cost"] += extra["cost"]; a["secs"] = round(a["secs"] + extra["secs"], 1); a["reply"] = extra["reply"] or a["reply"]
    time.sleep(2); after = files(); verdict, why = score(req, before, after, a["reply"])
    res["results"].append({"n": req["n"], "agent": req["agent"], "verdict": verdict, "why": why, "cost": round(a["cost"], 5), "secs": a["secs"], "tools": a["tools"], "error": a["error"], "followup": bool(extra), "reply": a["reply"][:700]})
    json.dump(res, open(out, "w"), indent=1); today = spend(a["cost"])
    done = len(res["results"]); ps = sum(1 for r in res["results"] if r["verdict"] == "pass")
    status(done, ps, 40, today, "part 2: 40 requests, repeat %d%s" % (REP, " (dev)" if TAG else ""))
    print("%02d %-4s %s %.4f USD %5.1fs %s" % (req["n"], req["agent"], verdict, a["cost"], a["secs"], "; ".join(why)), flush=True)
    if a["cost"] > 0.05 or today >= 0.9: print("STOP: cost limit"); break
print("score", sum(1 for r in res["results"] if r["verdict"] == "pass"), "of", len(res["results"]))
