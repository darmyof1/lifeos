#!/usr/bin/env python3
"""run54.py <arm A|B> <repeat> [first last] : runs the 28 requests of expected-28.json on a fresh scratch state and scores them from the files.
Scratch only (handover 54). One runner at a time (lock file). Usage example: python3 run54.py B 1"""
import json, os, re, subprocess, sys, time, fcntl
H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = H + "/handover/h54/runs"; os.makedirs(OUT, exist_ok=True)
ARM, REP = sys.argv[1], int(sys.argv[2]); LO = int(sys.argv[3]) if len(sys.argv) > 3 else 1; HI = int(sys.argv[4]) if len(sys.argv) > 4 else 28
NAME, PORT = {"A": ("54a", 18961), "B": ("54b", 18962)}[ARM]; S = H + "/scratch37-" + NAME; W = S + "/ws"
lock = open(H + "/handover/h54/run.lock", "w")
try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: sys.exit("another test script is running; only one at a time")
spec = json.load(open(HERE + "/expected-28.json"))
FILES = ["cho/health-plan.md", "clo/lifestyle.md", "cfo/budget.md", "cfo/investments.md", "cos/calendar-journal.md"]
def read(f):
    p = W + "/" + f.split("/")[0] + "/state/" + f.split("/")[1]
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""
def snap(): return {f: read(f) for f in FILES}
def env():
    e = dict(os.environ)
    for p in (H + "/loop1/env.sh", H + "/loop1/openai.env"):
        for l in open(p):
            l = l.strip()
            if l.startswith("export "): l = l[7:]
            if "=" in l and not l.startswith("#"): k, v = l.split("=", 1); e[k] = v.strip('"').strip("'")
    e.update(OPENCLAW_STATE_DIR=S + "/gw", OPENCLAW_CONFIG_PATH=S + "/gw/openclaw.json", OPENCLAW_GATEWAY_PORT=str(PORT), HOME=S + "/home", BUS_DB=S + "/bus.sqlite", BUS_WORKSPACES=W)
    return e
def find(o, k):
    if isinstance(o, dict):
        if k in o: return o
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            x = find(v, k)
            if x: return x
def ask(agent, sid, msg):
    t0 = time.time()
    try: r = subprocess.run(["openclaw", "agent", "--agent", agent, "--session-id", sid, "--timeout", "240", "-m", msg, "--json"], env=env(), capture_output=True, text=True, timeout=270)
    except subprocess.TimeoutExpired: return {"reply": "", "cost": 0.0, "secs": round(time.time() - t0, 1), "tools": [], "error": "timeout"}
    try: d = json.loads(r.stdout[r.stdout.index("{"):])
    except Exception: return {"reply": "", "cost": 0.0, "secs": round(time.time() - t0, 1), "tools": [], "error": "unparsed rc=%s" % r.returncode}
    a = find(d, "terminalReply") or {}; u = (find(d, "agentMeta") or {}).get("agentMeta", {}).get("usage", {})
    return {"reply": a.get("terminalReply", {}).get("text", ""), "cost": float((u.get("cost", {}) or {}).get("total") or 0), "secs": round(time.time() - t0, 1), "tools": a.get("toolSummary", {}).get("tools", []), "error": None}
def lines(t): return [l for l in t.split("\n") if l.strip()]
TOK = re.compile(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+){2,}")
def score(req, before, after, reply):
    why = []
    for f in FILES:  # nothing older edited, nothing removed
        if not after[f].startswith(before[f]): why.append("older line changed in %s" % f)
    added = {f: lines(after[f][len(before[f]):]) if after[f].startswith(before[f]) else [] for f in FILES}
    for f in FILES:
        tot = lines(after[f])
        if len(tot) != len(set(tot)): why.append("a line appears twice in %s" % f)
        lo, hi = req["adds"].get(f, [0, 0])
        if not lo <= len(added[f]) <= hi: why.append("%s gained %d lines, expected %d to %d" % (f, len(added[f]), lo, hi))
    for c in req["checks"]:
        if "share" in c:
            item = c["share"]; cf = lines(after["cfo/budget.md"]); paid = [l for l in added["cfo/budget.md"] if item in l.lower() and "paid" in l.lower()]
            plan = [l for l in cf if item in l.lower() and "planned" in l.lower() and l not in added["cfo/budget.md"]]
            ok = False
            if paid and plan:
                strip = lambda l: {t for t in TOK.findall(l) if not re.fullmatch(r"\d{4}-\d\d-\d\d", t) and item not in t.lower()}
                ok = bool(strip(paid[0]) & strip(plan[0]))
            if not ok: why.append("paid CFO line does not name the planned event")
            continue
        n = sum(1 for l in added[c["file"]] if all(s.lower() in l.lower() for s in c["has"]))
        want = c["count"] if isinstance(c["count"], list) else [c["count"], c["count"]]
        if not want[0] <= n <= want[1]: why.append("%d added lines in %s hold %s (expected %s)" % (n, c["file"].split("/")[1], "+".join(c["has"]), want))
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
def spent_today():
    p = H + "/handover/h54/progress.json"; d = json.load(open(p)); return d
def add_spend(x):
    p = H + "/handover/h54/progress.json"; d = json.load(open(p)); d["spent_usd"] = round(d.get("spent_usd", 0) + x, 4); day = time.strftime("%Y-%m-%d"); b = d.setdefault("spent_by_day", {}); b[day] = round(b.get(day, 0) + x, 4); d["spent_today"] = b[day]; json.dump(d, open(p, "w"), indent=1)
out = OUT + "/%s-r%d.json" % (ARM, REP)
res = json.load(open(out)) if os.path.exists(out) and LO > 1 else {"arm": ARM, "repeat": REP, "results": []}
if LO == 1:
    subprocess.run(["bash", H + "/handover/h54/gw54.sh", NAME, str(PORT), "reset"], check=True, stdout=subprocess.DEVNULL)
for req in spec["requests"]:
    if not LO <= req["n"] <= HI: continue
    before = snap(); sid = "h54-%s-r%d-q%02d" % (ARM, REP, req["n"]); a = ask(req["agent"], sid, req["message"]); extra = None
    if re.search(r"CHO or CLO|CLO or CHO", a["reply"]) and req["n"] == 14:
        extra = ask(req["agent"], sid, "CLO"); a["cost"] += extra["cost"]; a["secs"] = round(a["secs"] + extra["secs"], 1); a["reply"] = extra["reply"] or a["reply"]
    time.sleep(2); after = snap(); verdict, why = score(req, before, after, a["reply"])
    res["results"].append({"n": req["n"], "agent": req["agent"], "verdict": verdict, "why": why, "cost": round(a["cost"], 5), "secs": a["secs"], "tools": a["tools"], "error": a["error"], "followup": bool(extra), "reply": a["reply"][:600]})
    add_spend(a["cost"]); json.dump(res, open(out, "w"), indent=1)
    d = json.load(open(H + "/handover/h54/progress.json"))
    print("%02d %-4s %s %.4f USD %5.1fs %s" % (req["n"], req["agent"], verdict, a["cost"], a["secs"], "; ".join(why)), flush=True)
    if a["cost"] > 0.05: print("STOP: a run cost more than 0.05 USD"); break
    if d.get("spent_today", 0) >= 0.9: print("STOP: today's spend is near the 1 USD cap"); break
print("score", sum(1 for r in res["results"] if r["verdict"] == "pass"), "of", len(res["results"]))
