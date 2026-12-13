#!/usr/bin/env python3
"""Live, read-only: CFO lines per status, which event ID the COO forwarded, send errors. Counts and yes/no only."""
import os, re, json
H = os.path.expanduser("~")
exec(open(H + "/handover/h50/diag/diag.py").read().split('d = H + "/loop1/workspaces/clo/state/"')[0])
W = H + "/loop1/workspaces/"
def lines(a, item): return [l for n in sorted(os.listdir(W + a + "/state")) if not n.startswith("send-log") for l in open(W + a + "/state/" + n, errors="replace").read().split("\n") if item in l]
def st(l):
    f = [x.strip() for x in l.split("|")]; return f[2] if len(f) > 2 else "?"
def own(l): return l.rstrip(" .|").split("event ID:")[-1].split("|")[-1].strip(" .")
cfo = events("cfo")
for item in ("test-lamp5", "test-mirror5", "test-kettle5", "test-massage5"):
    cf = lines("cfo", item); src = lines("cho" if "massage" in item else "clo", item)
    pl = [own(l) for l in src if re.search(r"\bplanned\b", l) and not re.search(r"\bpaid\b", l)]
    pd = [own(l) for l in src if re.search(r"\bpaid\b", l)]
    has = lambda ids, s: any(i and re.search(re.escape(i) + r"(?![\w-])", s) for i in ids)
    msgs = [text(msg(e)) for k, ev in cfo.items() for at, e in ev if msg(e) and msg(e).get("role") == "user" and item in text(msg(e)) and re.search(r"\bpaid\b", text(msg(e)))]
    print("%s: own-chief lines planned %d paid %d | CFO lines planned %d paid %d | paid messages to CFO %d: carries planned ID %s, carries paid ID %s" % (
        item, len(pl), len(pd), sum(st(l) == "planned" for l in cf), sum(st(l) == "paid" for l in cf), len(msgs), yn(any(has(pl, m) for m in msgs)), yn(any(has(pd, m) for m in msgs))))
