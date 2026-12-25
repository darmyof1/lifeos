import re, json, os, calendar
H = os.path.expanduser("~")
exec(open(H + "/handover/h53/diag.py").read().split('d = H + "/loop1/workspaces/clo/state/"')[0])
start = calendar.timegm((2026, 12, 25, 8, 0, 0))  # 04:00 AST
for who in ("clo", "coo"):
    print("==", who)
    for k, evs in sorted(events(who).items()):
        last = ""
        for i, (at, e) in enumerate(evs):
            t = at / 1000 if at > 1e11 else at
            m = msg(e)
            if not m: continue
            if m.get("role") == "user": last = text(m)
            if t < start or m.get("role") != "assistant": continue
            for nm, a in calls(m):
                if isinstance(a, str):
                    try: a = json.loads(a)
                    except Exception: a = {"code": a}
                s = (a.get("code") or "") + json.dumps({x: y for x, y in a.items() if x != "code"})
                if "test-cushion10" not in s: continue
                kind = "sessions_send to " + ",".join(sorted(set(re.findall(r"agent:(\w+)", s)))) if "sessions_send" in s + nm else ("write/append" if re.search(r">>|appendFile|\.write|tee -a|edit", s) else nm)
                src = "CEO/CLI" if "Inter-session" not in last else "inter-session from " + ",".join(re.findall(r"sourceSession=agent:(\w+)", last)[:1])
                print("  %s %s session %s | turn from %s | %s | planned %s paid %s" % (hhmm(at), who, "main" if k.endswith(":main") else "explicit", src, kind, "y" if re.search(r"(?i)planned", s) else "n", "y" if re.search(r"(?i)\bpaid\b", s) else "n"))
