import os, sys, time
H = os.path.expanduser("~")
exec(open(H + "/handover/h50/diag/diag.py").read().split('d = H + "/loop1/workspaces/clo/state/"')[0])
import calendar
start = calendar.timegm((2026, 12, 13, 5, 43, 0)); tot = 0.0
for a in ("coo", "cos", "cho", "cfo", "clo"):
    for k, ev in events(a).items():
        for at, e in ev:
            t = at / 1000 if at > 1e11 else at
            m = msg(e)
            if m and t >= start: tot += (((m.get("usage") or {}).get("cost") or {}).get("total")) or 0
print("live model cost since 01:43 AST: %.4f USD" % tot)
