#!/usr/bin/env python3
"""Read-only diagnosis of gap 1. Prints counts and yes/no only: no text, no event ID, no session ID."""
import sqlite3, json, os, re, subprocess, time, collections
H = os.path.expanduser("~")

def events(agent):
    c = sqlite3.connect("file:%s/loop1/state/agents/%s/agent/openclaw-agent.sqlite?mode=ro" % (H, agent), uri=True)
    keys = dict(c.execute("select session_id, session_key from session_windows"))
    out = collections.defaultdict(list)
    for sid, seq, j, z, at in c.execute("select session_id, seq, event_json, event_zstd, created_at from transcript_events order by session_id, seq"):
        if not j and z:
            j = subprocess.run(["zstd", "-dqc"], input=z, capture_output=True, check=True).stdout.decode()
        try: d = json.loads(j)
        except Exception: continue
        out[keys.get(sid, "?")].append((at, d))
    return out

def msg(d): return d.get("message") if isinstance(d.get("message"), dict) else None
def parts(m):
    c = m.get("content")
    if isinstance(c, str): return [{"type": "text", "text": c}]
    return [p for p in (c or []) if isinstance(p, dict)]
def text(m): return "\n".join(p.get("text", "") for p in parts(m) if p.get("type") == "text")
def calls(m): return [(p.get("name"), p.get("arguments") or p.get("input") or {}) for p in parts(m) if p.get("type") in ("toolCall", "tool_use")]
def hhmm(at):
    t = at / 1000 if at > 1e11 else at
    return time.strftime("%H:%M", time.gmtime(t - 4 * 3600))
yn = lambda b: "yes" if b else "no"

def state_ids(item):
    r = {}
    for l in open(H + "/loop1/workspaces/clo/state/" + CLOFILE, errors="replace") if CLOFILE else []:
        f = [x.strip() for x in l.split("|")]
        if item in f or any(x.endswith(item) for x in f):
            st = "paid" if re.search(r"\bpaid\b", l) else "planned" if re.search(r"\bplan", l) else "other"
            m = re.search(r"event ID: *([^\s|]+)", l)
            r.setdefault(st, []).append(m.group(1) if m else f[-1])
    return r

d = H + "/loop1/workspaces/clo/state/"
names = [f for f in os.listdir(d) if os.path.isfile(d + f) and "test-pillow3" in open(d + f, errors="replace").read()]
CLOFILE = names[0] if names else None
print("CLO files holding test-pillow3:", len(names))
coo, cfo = events("coo"), events("cfo")
for item in ("test-pillow3", "test-vase4"):
    ids = state_ids(item)
    pl, pd = ids.get("planned", []), ids.get("paid", [])
    print("\n=== %s: CLO lines planned %d, paid %d, other %d; planned and paid event IDs differ: %s" % (item, len(pl), len(pd), len(ids.get("other", [])), yn(pl and pd and not set(pl) & set(pd))))
    sends = []
    for key, ev in coo.items():
        for at, e in ev:
            m = msg(e)
            if not m or m.get("role") != "assistant": continue
            for name, a in calls(m):
                blob = json.dumps(a)
                if name == "sessions_send" and item in blob and "cfo" in json.dumps({k: v for k, v in a.items() if k != "message"}).lower():
                    sends.append((at, a.get("message", "")))
    for n, (at, body) in enumerate(sorted(sends, key=lambda x: x[0]), 1):
        print("(a) COO->CFO send %d at %s AST: word paid %s; word planned %s; carries planned event ID %s; carries paid event ID %s; word PURCHASE %s; lines %d" % (
            n, hhmm(at), yn(re.search(r"\bpaid\b", body, re.I)), yn(re.search(r"\bplanned\b", body, re.I)),
            yn(any(i in body for i in pl)), yn(any(i in body for i in pd)), yn("PURCHASE" in body), body.count("\n") + 1))
    turns = 0
    for key, ev in cfo.items():
        for i, (at, e) in enumerate(ev):
            m = msg(e)
            if not m or m.get("role") != "user" or item not in text(m): continue
            turns += 1
            body = text(m)
            said, tools, errs, stops, after = [], collections.Counter(), 0, collections.Counter(), []
            budget_w = read_budget = 0
            for at2, e2 in ev[i + 1:]:
                m2 = msg(e2)
                if not m2:
                    after.append(e2.get("type")); continue
                if m2.get("role") == "user": break
                if m2.get("role") == "assistant":
                    if text(m2).strip(): said.append(text(m2))
                    stops[m2.get("stopReason")] += 1
                    for name, a in calls(m2):
                        tools[name] += 1
                        if name in ("write", "edit", "apply_patch") and "budget.md" in json.dumps(a): budget_w += 1
                        if "budget.md" in json.dumps(a): read_budget += 1
                elif m2.get("role") in ("toolResult", "tool"):
                    errs += bool(m2.get("isError"))
            s = "\n".join(said)
            w = lambda p: len(re.findall(p, s, re.I))
            print("(b) CFO turn %d at %s AST (session %s): message word paid %s; paid event ID in it %s; assistant reply text recorded %s; words already %d, recorded %d, duplicate %d, fail %d, planned %d, paid %d, NO_REPLY %d" % (
                turns, hhmm(at), "main" if key.endswith(":main") else "other", yn(re.search(r"\bpaid\b", body, re.I)), yn(any(x in body for x in pd)), yn(s.strip()),
                w(r"\balready\b"), w(r"\brecorded\b"), w(r"\bduplicat"), w(r"\bfail"), w(r"\bplanned\b"), w(r"\bpaid\b"), w(r"NO_REPLY")))
            print("(c)    tool calls %s; calls naming budget.md %d; writes/edits to budget.md %d; tool errors %d; stop reasons %s; other events %s" % (dict(tools), read_budget, budget_w, errs, dict(stops), dict(collections.Counter(after))))
    print("CFO turns naming %s: %d" % (item, turns))
    b = [l for l in open(H + "/loop1/workspaces/cfo/state/budget.md", errors="replace") if item in l]
    print("CFO budget lines naming it: %d; of them paid %d, planned %d" % (len(b), sum(bool(re.search(r"\|\s*paid\b", l)) for l in b), sum(bool(re.search(r"\|\s*planned\b", l)) for l in b)))
