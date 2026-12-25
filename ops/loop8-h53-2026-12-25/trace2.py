import re, json, os, calendar, collections
H = os.path.expanduser("~")
exec(open(H + "/handover/h53/diag.py").read().split('d = H + "/loop1/workspaces/clo/state/"')[0])
start = calendar.timegm((2026, 12, 25, 8, 0, 0))
print("(a) CLO user turns since 04:00 naming test-cushion10 (by session kind):")
for k, evs in sorted(events("clo").items()):
    for i, (at, e) in enumerate(evs):
        t = at / 1000 if at > 1e11 else at; m = msg(e)
        if t >= start and m and m.get("role") == "user" and "test-cushion10" in text(m):
            body = text(m); tools = collections.Counter(); writes = 0
            for at2, e2 in evs[i + 1:]:
                m2 = msg(e2)
                if m2 and m2.get("role") == "user": break
                if m2 and m2.get("role") == "assistant":
                    for nm, a in calls(m2):
                        s = json.dumps(a); tools[nm] += 1
                        if "sessions_send" in s: tools["sessions_send"] += 0
                        if re.search(r">>|appendFile|\.write|tee -a", s) and "test-cushion10" in s: writes += 1
            print("  %s %s | words: plan %s paid %s | %s | tool calls %s | appends naming it %d" % (hhmm(at), "explicit" if not k.endswith(":main") else "main", yn(re.search(r"(?i)plan", body)), yn(re.search(r"(?i)\bpaid\b", body)), "from CLI/CEO" if "Inter-session" not in body else "inter-session", dict(tools), writes))
print("(b) CLO paid message words, user turns naming test-1 or cushion10 with 'paid' in the CLO record:")
for k, evs in sorted(events("clo").items()):
    for at, e in evs:
        t = at / 1000 if at > 1e11 else at; m = msg(e)
        if t >= start and m and m.get("role") == "user" and re.search(r"test-1\b", text(m)): print("  %s user message names test-1: yes; names test-cushion10: %s" % (hhmm(at), yn("cushion10" in text(m))))
print("(c) COO -> CFO sends since 04:00 by item and status:")
c = collections.Counter()
for k, evs in events("coo").items():
    for at, e in evs:
        t = at / 1000 if at > 1e11 else at; m = msg(e)
        if t < start or not m or m.get("role") != "assistant": continue
        for nm, a in calls(m):
            s = json.dumps(a)
            if "sessions_send" in s + nm and "agent:cfo" in s:
                it = re.findall(r"test-[a-z0-9]+", s) or ["(none named)"]
                c[(it[0], "paid" if re.search(r"(?i)\bpaid\b", s) else "planned" if re.search(r"(?i)planned", s) else "other")] += 1
for k, v in sorted(c.items()): print("  ", k, v)
print("  total", sum(c.values()))
