#!/usr/bin/env python3
"""Whole-arm counts from the scratch session records (read-only, synthetic): COO sends by mode and result, queued sends and what followed, duplicates."""
import re, json, os, collections, sys
H = os.path.expanduser("~")
for arm, label in (("b", "reworded rule, chain, CHO, status, calendar"), ("c", "reworded rule, direct route")):
    S = H + "/scratch37-53" + arm
    src = open(H + "/handover/h53/diag.py").read().split('d = H + "/loop1/workspaces/clo/state/"')[0].replace('"file:%s/loop1/state/agents/%s/agent/openclaw-agent.sqlite?mode=ro" % (H, agent)', '"file:%s/gw/agents/%s/agent/openclaw-agent.sqlite?mode=ro" % (S, agent)')
    g = {"S": S, "H": H}; exec(src, g)
    events, msg, text, calls = g["events"], g["msg"], g["text"], g["calls"]
    sends = []
    for k, evs in events("coo").items():
        for i, (at, e) in enumerate(evs):
            m = msg(e)
            if not m or m.get("role") != "assistant": continue
            for nm, a in calls(m):
                if isinstance(a, str):
                    try: a = json.loads(a)
                    except Exception: a = {"code": a}
                s = (a.get("code") or "") + json.dumps({x: y for x, y in a.items() if x != "code"})
                if "sessions_send" not in s + str(nm): continue
                tgt = (re.findall(r"agent:(\w+):", s) or ["?"])[0]
                mode = (re.findall(r"mode['\"]?\s*[:=]\s*['\"](\w+)", s) or ["none"])[0]
                res = ""
                for at2, e2 in evs[i + 1:i + 6]:
                    m2 = msg(e2)
                    if m2 and m2.get("role") in ("toolResult", "tool"): res = text(m2) + (" ISERR" if m2.get("isError") else ""); break
                r = "queued" if re.search(r"queued", res) else "error" if re.search(r"ISERR|\"status\"\s*:\s*\"(error|failed|timeout)", res) else "completed" if "completed" in res else "no result"
                items = tuple(sorted(set(re.findall(r"test-[a-z0-9]+", s)))); st = "paid" if re.search(r"(?i)\bpaid\b", s) else "planned" if re.search(r"(?i)\bplanned\b", s) else "other"
                sends.append((at, tgt, mode, r, items, st, k))
    c = collections.Counter((s[2], s[3]) for s in sends)
    q = [s for s in sends if s[3] == "queued"]
    key = collections.Counter((s[1], s[4], s[5]) for s in sends if s[1] == "cfo" and s[4])
    resent = sum(v - 1 for v in key.values() if v > 1)
    print("== arm", arm, label)
    print("  COO sends in the record: %d; by (mode, result): %s" % (len(sends), {"%s/%s" % k: v for k, v in sorted(c.items())}))
    print("  sends that returned queued: %d; of those later ran: %d; resent (same target, item, status sent again): %d" % (len(q), 0 if not q else -1, resent))
    print("  sends with no result recorded: %d; errors: %d" % (sum(s[3] == "no result" for s in sends), sum(s[3] == "error" for s in sends)))
    # duplicate lines in the chiefs' state files (same item and status more than once)
    dup = collections.Counter()
    for a in ("cfo", "clo", "cho"):
        d = "%s/ws/%s/state/" % (S, a)
        for f in os.listdir(d):
            if f.startswith("send-log"): continue
            cnt = collections.Counter()
            for l in open(d + f, errors="replace"):
                it = re.findall(r"test-[a-z0-9]+", l)
                if not it: continue
                st = "paid" if re.search(r"(?i)\bpaid\b", l) else "planned" if re.search(r"(?i)\bplan", l) else "other"
                cnt[(it[0], st)] += 1
            dup[a] += sum(v - 1 for v in cnt.values() if v > 1)
    print("  duplicate lines (same item and status again) in the CFO / CLO / CHO files: %s" % dict(dup))
    # duplicate messages the CFO received: same item and status twice
    cnt = collections.Counter()
    for k, evs in events("cfo").items():
        for at, e in evs:
            m = msg(e)
            if m and m.get("role") == "user" and "Inter-session" in text(m) and "PURCHASE" in text(m):
                t = text(m); it = re.findall(r"test-[a-z0-9]+", t)
                if it: cnt[(it[0], "paid" if re.search(r"(?i)\bpaid\b", t) else "planned")] += 1
    print("  PURCHASE messages the CFO received: %d; same item and status received more than once: %d (extra messages %d)" % (sum(cnt.values()), sum(v > 1 for v in cnt.values()), sum(v - 1 for v in cnt.values() if v > 1)))
