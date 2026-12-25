import re, json, os, collections, time
H = os.path.expanduser("~")
for arm in ("b", "c"):
    S = H + "/scratch37-53" + arm
    src = open(H + "/handover/h53/diag.py").read().split('d = H + "/loop1/workspaces/clo/state/"')[0].replace('"file:%s/loop1/state/agents/%s/agent/openclaw-agent.sqlite?mode=ro" % (H, agent)', '"file:%s/gw/agents/%s/agent/openclaw-agent.sqlite?mode=ro" % (S, agent)')
    g = {"S": S, "H": H}; exec(src, g)
    events, msg, text, calls = g["events"], g["msg"], g["text"], g["calls"]
    rows = []
    for k, evs in events("coo").items():
        for at, e in evs:
            m = msg(e)
            if not m or m.get("role") != "assistant": continue
            for nm, a in calls(m):
                if isinstance(a, str):
                    try: a = json.loads(a)
                    except Exception: a = {"code": a}
                s = (a.get("code") or "") + json.dumps({x: y for x, y in a.items() if x != "code"})
                if "sessions_send" not in s + str(nm) or "agent:cfo:" not in s: continue
                it = re.findall(r"test-[a-z0-9]+", s)
                if not it: continue
                rows.append((at, it[0], "paid" if re.search(r"(?i)\bpaid\b", s) else "planned", len(re.findall(r"coo-\d{8}-\d{4}-[a-z]+-\d\d|loop53-[\w-]+", s))))
    rows.sort()
    key = collections.defaultdict(list)
    for at, it, st, n in rows: key[(it, st)].append(at)
    lines = collections.Counter()
    for l in open(S + "/ws/cfo/state/budget.md", errors="replace"):
        it = re.findall(r"test-[a-z0-9]+", l)
        if it: lines[(it[0], "paid" if re.search(r"(?i)\bpaid\b", l) else "planned")] += 1
    print("arm", arm, ": COO->CFO sends", len(rows), "| (item,status) sent more than once:", [(k[0], k[1], len(v), "secs apart %s" % [round((v[i + 1] - v[i]) / (1000 if v[i] > 1e11 else 1)) for i in range(len(v) - 1)]) for k, v in key.items() if len(v) > 1])
    print("   of those, CFO lines for the same item and status:", [(k[0], k[1], lines[k]) for k, v in key.items() if len(v) > 1])
    print("   items with 2+ CFO lines of the same status:", [(k[0], k[1], v) for k, v in lines.items() if v > 1 and k[0] != "test-meals2"])
