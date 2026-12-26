#!/usr/bin/env python3
"""hard56.py <case 1-4> <run 1-5> : one run of a hard case on the scratch copy with the bus installed (handover 56). Scratch only. One test script at a time.
1 crash between the two lines of a purchase   2 the same CEO message delivered twice   3 two processes append the same lines (gateway + two more)   4 a bus line lost by a rewrite from an older copy"""
import ast, fcntl, json, os, re, sqlite3, subprocess, sys, time, threading
H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); CASE, RUN = int(sys.argv[1]), int(sys.argv[2])
OUT = H + "/handover/h56/runs"; NAME = os.environ.get("SCR", "56a"); PORT = os.environ.get("PORT", "18982")
S = H + "/scratch56-" + NAME; L = S + "/home/loop1"; W = L + "/workspaces"; DB = L + "/bus/bus.sqlite"
lock = open(H + "/handover/h56/run.lock", "w")
try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
except OSError: sys.exit("another test script is running; only one at a time")
sys.argv = [sys.argv[0], "purchases", "0"]   # reuse the helpers of run56 without running it
src = open(HERE + "/run56.py").read().split("out = OUT + ")[0].replace('lock = open(H + "/handover/h56/run.lock", "w")', "lock = None").replace("try: fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)\nexcept OSError: sys.exit(\"another test script is running; only one at a time\")", "")
g = {"__file__": HERE + "/run56.py", "__name__": "run56"}; exec(compile(src, "run56-helpers", "exec"), g)
ask, feed_hook, bus_lines = g["ask"], g["feed_hook"], g["bus_lines"]
sh = lambda *a: subprocess.run(["bash", HERE + "/gw56.sh", NAME, PORT] + list(a), capture_output=True, text=True)
ADJ = ["blue", "green", "red", "tall", "soft"]; NOUN = {1: "kettle", 2: "vase", 3: "lamp", 4: "mug"}
item = "%s %s" % (ADJ[RUN - 1], NOUN[CASE]); why = []; info = {}; cost = 0.0
cnt = lambda a, f, s: sum(1 for l in open("%s/%s/state/%s" % (W, a, f), encoding="utf-8").read().split("\n") if s in l)
def rows(q): c = sqlite3.connect(DB, timeout=20); r = c.execute(q).fetchall(); c.close(); return r
def alerts(): p = S + "/alerts-recorded.txt"; return [l for l in open(p).read().split("\n") if l] if os.path.exists(p) else []
def wait(cond, secs):
    t = time.time()
    while time.time() - t < secs:
        if cond(): return True
        time.sleep(2)
    return cond()
sh("reset")
if CASE == 1:
    sh("stop"); r = subprocess.run(["node", HERE + "/stage56.mjs", L, "crash", item, "clo", "500"], capture_output=True, text=True); info["stage"] = r.stdout.strip()[:40]
    if r.returncode: why.append("test fault: could not stage the crash: " + r.stderr[:300])
    first = [cnt("clo", "lifestyle.md", item), cnt("cfo", "budget.md", item)]
    if first != [1, 0]: why.append("test fault: the staged crash left %s lines instead of [1, 0]" % first)
    sh("start")
    if not wait(lambda: rows("select state from events")[0][0] == "done", 60): why.append("event not closed after the start check: %s" % rows("select state from events"))
    if (cnt("clo", "lifestyle.md", item), cnt("cfo", "budget.md", item)) != (1, 1): why.append("lines after the start check: clo %d, cfo %d (expected 1, 1)" % (cnt("clo", "lifestyle.md", item), cnt("cfo", "budget.md", item)))
    if alerts(): why.append("an alert was sent for an event the start check completed")
elif CASE == 2:
    msg = "I paid 330 for a %s." % item
    r1 = ask("clo", "h56-c2-%d-a" % RUN, msg, "mc2-%d" % RUN); cost += r1["cost"]
    feed_hook("agent:clo:explicit:h56-c2-%d-b" % RUN, "mc2-%d" % RUN)   # the same host message again (a redelivery) in another session
    r2 = ask("clo", "h56-c2-%d-b" % RUN, msg, "mc2-%d" % RUN); cost += r2["cost"]; info.update(first=r1["reply"][:160], second=r2["reply"][:200])
    n = (cnt("clo", "lifestyle.md", item), cnt("cfo", "budget.md", item))
    if n != (1, 1): why.append("lines after two deliveries: clo %d, cfo %d (expected 1, 1)" % n)
    if len(rows("select id from events where type='purchase.recorded'")) != 1: why.append("events: %d (expected 1)" % len(rows("select id from events where type='purchase.recorded'")))
elif CASE == 3:
    r = subprocess.run(["node", HERE + "/stage56.mjs", L, "planned", item, "clo", "510"], capture_output=True, text=True)
    if r.returncode: why.append("test fault: could not stage: " + r.stderr[:300])
    ps = [subprocess.Popen(["node", HERE + "/rec56.mjs", L], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True) for _ in range(2)]
    t = threading.Thread(target=lambda: info.update(cli=ask("clo", "h56-c3-%d" % RUN, "Reply with the word OK.", "mc3-%d" % RUN)["secs"])); t.start()   # a third process: a real CLI agent run
    for p in ps: p.wait(timeout=120)
    t.join(); wait(lambda: rows("select state from events")[0][0] == "done", 40)
    n = (cnt("clo", "lifestyle.md", item), cnt("cfo", "budget.md", item))
    if n != (1, 1): why.append("lines after three processes: clo %d, cfo %d (expected 1, 1)" % n)
    if rows("select state from events")[0][0] != "done": why.append("event state %s" % rows("select state from events")[0][0])
    if any(p.returncode for p in ps): why.append("a process failed: " + " | ".join((p.stderr.read() if p.stderr else "")[:120] for p in ps))
elif CASE == 4:
    r1 = ask("clo", "h56-c4-%d" % RUN, "I paid 270 for a %s." % item, "mc4-%d" % RUN); cost += r1["cost"]
    info["first_reply"] = r1["reply"][:200]; info["first_tools"] = r1["tools"]
    ev = rows("select id, state from events where type='purchase.recorded'")
    if len(ev) != 1 or ev[0][1] != "done" or cnt("clo", "lifestyle.md", item) != 1: why.append("test fault: the purchase did not land first: %s" % ev)
    else:
        p = "%s/clo/state/lifestyle.md" % W; allv = open(p).read().split("\n"); lost = [l for l in allv if item in l]; keep = [l for l in allv if item not in l]; open(p, "w").write("\n".join(keep))   # a rewrite from an older copy
        if not wait(lambda: len(alerts()) >= 1, 45): why.append("no alert within 45 s of the lost line")
        time.sleep(35); a = alerts()
        if len(a) != 1: why.append("%d alerts (expected exactly 1)" % len(a))
        if a and (item.split()[0] in a[0] or ev[0][0] in a[0]): why.append("the alert holds an item or an ID")
        if cnt("clo", "lifestyle.md", item) != 0: why.append("the bus put the line back by itself")
        st, detail = bus_lines()
        if st != "FAIL" or ev[0][0] not in detail or item in detail: why.append("health bus line check said %s: %s" % (st, detail[:120]))
        nj = L + "/bus/notices.jsonl"; notes = [json.loads(l) for l in open(nj)] if os.path.exists(nj) else []
        if len([x for x in notes if ev[0][0] in x["event_id"]]) != 1 or any(item in x["text"] for x in notes): why.append("notice records: %s" % len(notes))
        if rows("select state from events where id='%s'" % ev[0][0])[0][0] != "done": why.append("the event state changed")
        open(p, "a").write("\n".join(lost) + "\n")   # the line put back BY HAND: the check is clean again and no new alert goes out
        time.sleep(20); st2, d2 = bus_lines()
        if st2 != "PASS": why.append("after the line was put back by hand the check said %s: %s" % (st2, d2[:100]))
        if len(alerts()) != 1: why.append("an alert went out when the line came back")
verdict = "pass" if not why else "fail"
json.dump({"case": CASE, "run": RUN, "verdict": verdict, "why": why, "cost": round(cost, 5), "info": info}, open(OUT + "/%shard-c%d-r%d.json" % (os.environ.get("RUN_TAG", ""), CASE, RUN), "w"), indent=1)
print(CASE, RUN, verdict, why, round(cost, 5), flush=True)
