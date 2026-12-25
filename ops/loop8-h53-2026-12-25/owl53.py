import re, json, os
H = os.path.expanduser("~"); S = H + "/scratch37-53n"
src = open(H + "/handover/h53/diag.py").read().split('d = H + "/loop1/workspaces/clo/state/"')[0].replace('"file:%s/loop1/state/agents/%s/agent/openclaw-agent.sqlite?mode=ro" % (H, agent)', '"file:%s/gw/agents/%s/agent/openclaw-agent.sqlite?mode=ro" % (S, agent)')
g = {"S": S, "H": H}; exec(src, g); events, msg, text, calls, hhmm = g["events"], g["msg"], g["text"], g["calls"], g["hhmm"]
for item in ("test-owl10", "test-quail10"):
    print("==", item)
    for k, evs in sorted(events("coo").items()):
        last_user = ""
        for i, (at, e) in enumerate(evs):
            m = msg(e)
            if not m: continue
            if m.get("role") == "user": last_user = text(m)
            if m.get("role") != "assistant": continue
            for nm, a in calls(m):
                if isinstance(a, str):
                    try: a = json.loads(a)
                    except Exception: a = {"code": a}
                s = (a.get("code") or "") + json.dumps({x: y for x, y in a.items() if x != "code"})
                if "sessions_send" in s + str(nm) and item in s:
                    to = (re.findall(r"agent:(\w+):", s) or ["?"])[0]
                    src_kind = "inter-session from " + (re.findall(r"sourceSession=agent:(\w+)", last_user) or ["?"])[0] if "Inter-session" in last_user else "the CEO's message"
                    print("  %s | COO session %s | turn started by: %s | sends to %s | %s" % (hhmm(at), "main" if k.endswith(":main") else "explicit", src_kind, to, "paid" if re.search(r"(?i)\bpaid\b", s) else "planned"))
