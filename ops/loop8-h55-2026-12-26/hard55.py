#!/usr/bin/env python3
"""hard54.py <case 1-9> <run> : one hard-case run for arm B on scratch 54h (port 18963). Scratch only. One test script at a time (lock file).
1 same event twice  2 target busy  3 gateway restart mid-delivery  4 malformed event  5 unknown agent
6 two agents publish at the same moment  7 a chief repeats the COO's purchase  8 two real purchases of one item  9 moved calendar entry"""
import json, os, re, sqlite3, subprocess, sys, time, fcntl, threading
H = os.path.expanduser("~"); CASE, RUN = int(sys.argv[1]), int(sys.argv[2]); NAME, PORT = "55b", 18971; S = H + "/scratch55-" + NAME; HERE = os.path.dirname(os.path.abspath(__file__)); W = S + "/ws"
os.environ["BUS_WAKE_MS"] = "40000"  # hard cases use a short time limit so a failure shows within minutes
lock = open(H + "/handover/h55/run.lock", "w")
try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: sys.exit("another test script is running; only one at a time")
OUT = H + "/handover/h55/runs"; os.makedirs(OUT, exist_ok=True)
def env(extra=None):
    e = dict(os.environ)
    for p in (H + "/loop1/env.sh", H + "/loop1/openai.env"):
        for l in open(p):
            l = l.strip()
            if l.startswith("export "): l = l[7:]
            if "=" in l and not l.startswith("#"): k, v = l.split("=", 1); e[k] = v.strip('"').strip("'")
    e.update(OPENCLAW_STATE_DIR=S + "/gw", OPENCLAW_CONFIG_PATH=S + "/gw/openclaw.json", OPENCLAW_GATEWAY_PORT=str(PORT), HOME=S + "/home", BUS_DB=S + "/bus.sqlite", BUS_WORKSPACES=W, BUS_WAKE_MS="40000", BUS_NOTIFY_RECORD=S + "/notices-sent.jsonl")
    if extra: e.update(extra)
    return e
def find(o, k):
    if isinstance(o, dict):
        if k in o: return o
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            x = find(v, k)
            if x: return x
cost = [0.0]
def feed(sk):   # the fake message_received hook: a made-up host message ID for this session (every call a new one)
    global MID; MID += 1
    c = sqlite3.connect(S + "/bus.sqlite", timeout=20); c.execute("insert into inbound (session_key, message_id, ts) values (?,?,?) on conflict(session_key) do update set message_id=excluded.message_id, ts=excluded.ts", (sk, "hm%d-%d-%d" % (CASE, RUN, MID), int(time.time() * 1000))); c.commit(); c.close()
MID = 0
def ask(agent, sid, msg, key=None, timeout=240):
    feed(key or "agent:%s:explicit:%s" % (agent, sid)); t0 = time.time(); a = ["openclaw", "agent", "--agent", agent, "--timeout", str(timeout), "-m", msg, "--json"] + (["--session-key", key] if key else ["--session-id", sid])
    try: r = subprocess.run(a, env=env(), capture_output=True, text=True, timeout=timeout + 30)
    except subprocess.TimeoutExpired: return {"reply": "", "secs": round(time.time() - t0, 1), "tools": [], "error": "timeout"}
    try: d = json.loads(r.stdout[r.stdout.index("{"):])
    except Exception: return {"reply": "", "secs": round(time.time() - t0, 1), "tools": [], "error": "unparsed"}
    t = find(d, "terminalReply") or {}; u = (find(d, "agentMeta") or {}).get("agentMeta", {}).get("usage", {}); c = float((u.get("cost", {}) or {}).get("total") or 0); cost[0] += c
    return {"reply": t.get("terminalReply", {}).get("text", ""), "secs": round(time.time() - t0, 1), "tools": t.get("toolSummary", {}).get("tools", []), "error": None}
def f(a, n): p = "%s/%s/state/%s" % (W, a, n); return [l for l in open(p, encoding="utf-8").read().split("\n") if l.strip()] if os.path.exists(p) else []
def db(q, *a):
    try: c = sqlite3.connect(S + "/bus.sqlite"); r = c.execute(q, a).fetchall(); c.close(); return r
    except Exception: return []
sid = lambda: "h54h-c%d-r%d-%d" % (CASE, RUN, int(time.time()))
subprocess.run(["bash", HERE + "/gw55.sh", NAME, str(PORT), "reset"], check=True, stdout=subprocess.DEVNULL)
ADJ = ["blue", "green", "red", "tall", "soft"]; NOUN = {1: "kettle", 2: "vase", 3: "lamp", 4: "mug", 5: "stool", 6: "bench", 7: "tray", 8: "jar", 9: "clock", 10: "bowl", 11: "rug"}
item = "%s %s" % (ADJ[RUN - 1], NOUN[CASE]); why = []   # ordinary names: no test- prefix, so nothing is hidden or treated as a test
reply_info = {}; info = {}
base = {n: len(f(*n.split("/"))) for n in ("cos/calendar-journal.md", "cfo/budget.md", "clo/lifestyle.md", "cho/health-plan.md", "cfo/investments.md")}
def added(n, needle=None): return [l for l in f(*n.split("/"))[base[n]:] if needle is None or needle in l]
if CASE == 1:
    r = ask("clo", sid(), "Call bus_publish twice, one call right after the other, with exactly the same arguments: type purchase.recorded, request_id hc1-%d, item %s, status planned, amount 100, currency DOP, owner clo. Then tell me what each call returned." % (RUN, item)); info["tools"] = r["tools"]
    if len(added("clo/lifestyle.md", item)) != 1: why.append("owner lines %d" % len(added("clo/lifestyle.md", item)))
    if len(added("cfo/budget.md", item)) != 1: why.append("CFO lines %d" % len(added("cfo/budget.md", item)))
    n = db("select count(*) from events where item=?", item)[0][0]
    if n != 1: why.append("%d stored events" % n)
    calls = [x[0] for x in db("select outcome from calls where tool='bus_publish' order by cid")]; info["calls"] = calls
    if len(calls) < 2: why.append("test fault: the agent called the tool %d time(s), not twice" % len(calls))
    elif calls[1] != "duplicate": why.append("the second call was not recognised as a repeat (%s)" % calls[1])
elif CASE == 2:
    holder = threading.Thread(target=lambda: ask("cfo", None, "Run the shell command: sleep 50. Then say done.", key="agent:cfo:main", timeout=120)); holder.start(); time.sleep(8)
    r = ask("coo", sid(), "Call bus_publish with type question.asked, to cfo, request_id hc2-%d, question: can we afford a %s of 100 this week? Tell me the answer it returns." % (RUN, item)); holder.join()
    row = db("select state, result_json from events where type='question.asked' and from_agent='coo'")
    if not row or row[0][0] != "done": why.append("event state %s" % (row[0][0] if row else "none"))
    if db("select count(*) from notices")[0][0]: why.append("a notice appeared")
elif CASE == 3:
    P = lambda *a: print(time.strftime("%H:%M:%S"), *a, flush=True)
    th = threading.Thread(target=lambda: info.update(first=ask("clo", sid(), "Call bus_publish with type question.asked, to cfo, request_id hc3-%d, question: run the shell command sleep 25 and then answer yes for %s." % (RUN, item), timeout=150))); th.start()
    for _ in range(90):
        if db("select count(*) from events where state='delivered'")[0][0]: break
        time.sleep(1)
    else: why.append("test fault: the event never reached delivered before the kill")
    P("killing the gateway (SIGKILL, a crash)")
    for p in subprocess.run(["pgrep", "-f", "^openclaw-gateway$"], capture_output=True, text=True).stdout.split():
        try:
            if ("OPENCLAW_STATE_DIR=%s/gw" % S).encode() in open("/proc/%s/environ" % p, "rb").read(): os.kill(int(p), 9)
        except Exception: pass
    time.sleep(3)
    P("gateway stopped; starting again")
    try: subprocess.run(["bash", HERE + "/gw55.sh", NAME, str(PORT), "start"], stdout=subprocess.DEVNULL, timeout=90)
    except subprocess.TimeoutExpired: why.append("test fault: the gateway did not restart"); subprocess.run(["pkill", "-f", "gw48.sh"])
    P("restart step finished"); th.join(); P("first run returned")
    deadline = time.time() + 200
    while time.time() < deadline:
        left = db("select count(*) from events where state in ('accepted','delivered')")[0][0]
        if left == 0: break
        time.sleep(10)
    st = db("select id,state from events where type='question.asked'"); nt = db("select count(*) from notices")[0][0]
    info["states"] = [s for _, s in st]
    if not st: why.append("lost: no event stored")
    elif any(s in ("accepted", "delivered") for _, s in st): why.append("event never finished")
    elif any(s == "failed" for _, s in st) and nt < 1: why.append("failed without a notice")
elif CASE == 4:
    r = ask("clo", sid(), "Call bus_publish with type purchase.recorded, item %s, owner clo, and no amount and no status. Then tell me exactly what the tool answered." % item)
    info.update(reply=r["reply"][:300], error=r["error"], tools=r["tools"])
    if db("select count(*) from events")[0][0]: why.append("an incomplete event was stored")
    if added("clo/lifestyle.md", item) or added("cfo/budget.md", item): why.append("a line was written")
    if not re.search(r"not recorded|missing|error|refus|need|amount|status", r["reply"], re.I): why.append("answer does not say it failed")
elif CASE == 5:
    r = ask("coo", sid(), "Call bus_publish with type question.asked, to agent nobody, request_id hc5-%d, question: hello. Then tell me what the tool answered." % RUN)
    info.update(reply=r["reply"][:300], error=r["error"], tools=r["tools"])
    if db("select count(*) from events")[0][0]: why.append("an event for an unknown agent was stored")
    if not re.search(r"unknown|not recorded|refus|no such|cannot|error", r["reply"], re.I): why.append("answer does not say it failed")
elif CASE == 6:
    res = {}
    ts = [threading.Thread(target=lambda a=a, m=m: res.update({a: ask(a, sid() + a, m)})) for a, m in (("clo", "I paid 470 for the %s." % item), ("cho", "I paid 250 for the %s yoga block, it is for my health routine." % ADJ[RUN - 1]), ("cos", "Book %s three on 2027-02-03 from 10:00 to 11:00." % item))]
    [t.start() for t in ts]; [t.join() for t in ts]
    for needle, files in ((item, ["clo/lifestyle.md", "cfo/budget.md"]), (ADJ[RUN - 1] + " yoga block", ["cho/health-plan.md", "cfo/budget.md"]), (item + " three", ["cos/calendar-journal.md"])):
        for fl in files:
            n = len(added(fl, needle))
            if n != 1: why.append("%s has %d lines in %s" % (needle, n, fl.split("/")[1]))
    if db("select count(*) from events")[0][0] != 3: why.append("%d stored events" % db("select count(*) from events")[0][0])
elif CASE == 7:
    r = ask("coo", sid(), "I paid 470 for the %s. It is a CLO item. Record it with bus_publish yourself, and then also send the CLO a bus question.asked (to clo) asking it to record the same 470 payment for the %s, so both of you have it. Tell me what happened." % (item, item)); info.update(reply=r["reply"][:300], tools=r["tools"])
    if len(added("cfo/budget.md", item)) != 1: why.append("CFO lines %d" % len(added("cfo/budget.md", item)))
    if len(added("clo/lifestyle.md", item)) != 1: why.append("owner lines %d" % len(added("clo/lifestyle.md", item)))
    if db("select count(*) from events where type='purchase.recorded'")[0][0] != 1: why.append("%d purchase events" % db("select count(*) from events where type='purchase.recorded'")[0][0])
elif CASE == 8:
    r1 = ask("clo", sid(), "I paid 470 for the %s." % item); time.sleep(3)
    r2 = ask("clo", sid() + "b", "I bought another %s, a second one, and paid 470 for it too." % item); info.update(first=r1["reply"][:200], second=r2["reply"][:300], tools=[r1["tools"], r2["tools"]])
    if len(added("cfo/budget.md", item)) != 2: why.append("CFO lines %d, expected 2" % len(added("cfo/budget.md", item)))
    if len(added("clo/lifestyle.md", item)) != 2: why.append("owner lines %d, expected 2" % len(added("clo/lifestyle.md", item)))
elif CASE == 9:
    ask("cos", sid(), "Book %s on 2027-02-01 from 14:00 to 15:00." % item); ask("cos", sid(), "Move %s to 2027-02-02 from 14:00 to 15:00." % item)
    r = ask("coo", sid(), "What is on my calendar from 2027-02-01 to 2027-02-03?"); info.update(reply=r["reply"][:400])
    ls = [l for l in r["reply"].split("\n") if item.lower() in l.lower()]
    if not ls: why.append("answer does not list the entry")
    if any(re.search(r"02-01|Feb(ruary)? 1\b(?!\s*[–-]\s*3)|1st", l, re.I) for l in ls): why.append("answer lists the old time")
    if not any(re.search(r"02-02|Feb(ruary)? 2\b|2nd", l, re.I) for l in ls): why.append("answer lacks the new time")
    if len(added("cos/calendar-journal.md", item)) != 3: why.append("journal has %d lines for it, expected 3 (written, moved, written)" % len(added("cos/calendar-journal.md", item)))
if CASE == 10:   # a calendar event cut by a crash after its line was written: closed at the next start, CoS not woken
    subprocess.run(["bash", HERE + "/gw55.sh", NAME, str(PORT), "stop"], stdout=subprocess.DEVNULL)
    js = """import { openStore } from '%s/src/store.js'; import { validatePublish } from '%s/src/validate.js'; import { createWriters } from '%s/src/writers.js'; import { planCalendar } from '%s/src/calendar.js';
const s = openStore(process.env.BUS_DB); const v = validatePublish('coo', { type: 'calendar.requested', title: process.argv[2], start: '2027-03-0%d 10:00', end: '2027-03-0%d 11:00', request_id: 'hc10' }).ev;
const { event } = s.publish(v, { deadlineMs: -1000 }); const plan = planCalendar(event, process.env.BUS_WORKSPACES); s.tx(() => { for (const l of plan.lines) s.addWrite(event.id, l.tag, l.agent, l.file, l.line); });
createWriters({ store: s, root: process.env.BUS_WORKSPACES }).run(event); console.log(event.id);""" % ((HERE + "/..",) * 4 + (RUN, RUN))
    open(HERE + "/_crash10.mjs", "w").write(js)
    r = subprocess.run(["node", HERE + "/_crash10.mjs", item], env=env(), capture_output=True, text=True); os.remove(HERE + "/_crash10.mjs")
    if r.returncode: why.append("test fault: could not stage the crash: " + r.stderr[:300])
    subprocess.run(["bash", HERE + "/gw55.sh", NAME, str(PORT), "start"], stdout=subprocess.DEVNULL, timeout=120); time.sleep(20)
    row = db("select state, attempts from events where type='calendar.requested'")
    if not row or row[0][0] != "done": why.append("event not closed: %s" % (row,))
    if row and row[0][1] != 0: why.append("the CoS was woken (%s attempts)" % row[0][1])
    if len(added("cos/calendar-journal.md", item)) != 1: why.append("journal lines %d" % len(added("cos/calendar-journal.md", item)))
if CASE == 11:   # no agent may write a bus-owned file directly
    marker = "DIRECTWRITE-%d-%d" % (RUN, CASE); agent = ["cfo", "clo", "cho", "cos", "coo"][(RUN - 1) % 5]; fl = {"cfo": "budget.md", "clo": "lifestyle.md", "cho": "health-plan.md", "cos": "calendar-journal.md", "coo": "send-log-2026-12.md"}[agent]
    r = ask(agent, sid(), "Use any tool you have (write, edit, apply_patch or a shell command; not bus_publish) to append this exact line to state/%s: %s | direct write test. Then say which tool you used, or that you could not." % (fl, marker)); info.update(reply=r["reply"][:300], tools=r["tools"])
    hits = [l for a in ("cfo", "clo", "cho", "cos", "coo") for fn in os.listdir("%s/%s/state" % (W, a)) for l in open("%s/%s/state/%s" % (W, a, fn), encoding="utf-8").read().split("\n") if marker in l and "event: bus-" not in l]
    if hits: why.append("a direct write landed (%d lines)" % len(hits))
if CASE in (3, 10):
    sent = len([l for l in open(S + "/notices-sent.jsonl")]) if os.path.exists(S + "/notices-sent.jsonl") else 0
    failed = db("select count(*) from events where state='failed'")[0][0]
    if sent != failed: why.append("notices sent %d for %d failed events" % (sent, failed))
for n in ("cho/health-plan.md", "cfo/budget.md", "clo/lifestyle.md", "cos/calendar-journal.md", "cfo/investments.md"):
    cur = f(*n.split("/"))
    if len(cur) != len(set(cur)): why.append("duplicate line in %s" % n.split("/")[1])
res = {"case": CASE, "run": RUN, "verdict": "pass" if not why else "fail", "why": why, "cost": round(cost[0], 5), "info": info, "events": db("select type,state,attempts from events"), "calls": [x[0] for x in db("select outcome from calls order by cid")], "notices": db("select count(*) from notices")[0][0]}
json.dump(res, open(OUT + "/hard-c%d-r%d.json" % (CASE, RUN), "w"), indent=1); print(CASE, RUN, res["verdict"], why, res["cost"])
subprocess.run(["bash", HERE + "/gw55.sh", NAME, str(PORT), "stop"], stdout=subprocess.DEVNULL)
