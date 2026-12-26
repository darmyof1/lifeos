#!/usr/bin/env bash
# parity56.sh : the chiefs' file comparison of the health check, end to end (handover 56). A scratch copy whose agent files are the REPO copies with MADE-UP channel IDs filled in,
# a made-up slack-channels.env in the live format (never the live file), the bus installed with the real install script, then the real health check. Then one line of one agent
# file is changed and the check must FAIL. Prints the parity and bus lines only. Scratch only; no gateway.
set -uo pipefail
H="$(cd "$(dirname "$0")" && pwd)"; N=56p; S=$HOME/scratch56-$N; L=$S/home/loop1; R=$HOME/work56/agent-files
python3 $H/mk56.py $N 18990 | tail -1
python3 - "$L" "$R" <<'PY'
import os, shutil, sys
L, R = sys.argv[1:3]
ids = {"COO": "operations-coo", "COS": "staff-cos", "CHO": "health-cho", "CFO": "finance-cfo", "CLO": "lifestyle-clo"}
made = {k: "madeupid-" + t.lower() for t, k in ids.items()}   # made up, not the format of a real ID
open(L + "/slack-channels.env", "w").write("".join("%s=%s\n" % (k, v) for k, v in made.items()))
par = {"coo": "executive/coo", "cos": "executive/cos", "cho": "department/cho", "cfo": "department/cfo", "clo": "department/clo"}
for a, d in par.items():
    for f in ("AGENTS.md", "SOUL.md", "IDENTITY.md", "USER.md"):
        p = "%s/agent-files/%s/%s" % (os.path.dirname(R), d, f)
        if not os.path.exists(p) or os.path.getsize(p) == 0: continue
        t = open(p, encoding="utf-8").read()
        for T, k in ids.items(): t = t.replace("{{%s_CHANNEL_ID}}" % T, made[k])
        open("%s/workspaces/%s/%s" % (L, a, f), "w", encoding="utf-8").write(t)
PY
for a in coo cos cho cfo clo; do (cd $L/workspaces/$a && git add -A && git -c user.name=s -c user.email=s@l commit -q -m "repo copies" 2>/dev/null); done
bash $H/inst56.sh $N | tail -2 | cut -c1-80
hc() { (cd $S/home && HOME=$S/home timeout 250 python3 $HOME/work56/deploy/loop1/health-check.py 2>&1 | grep -E 'parity (coo|cos|cho|cfo|clo)/AGENTS|bus tools|bus lines|bus store|FAIL  .*(read-only|file tools)' | cut -c1-150); }
echo "--- check on the installed copy"; hc
python3 - "$L/workspaces/cho/AGENTS.md" <<'PY'
import sys
p = sys.argv[1]; t = open(p, encoding="utf-8").read().split("\n")
i = next(i for i, l in enumerate(t) if l.startswith("- Domains")); t[i] = t[i] + " (one word changed by the test)"; open(p, "w", encoding="utf-8").write("\n".join(t))
PY
echo "--- the same check after one line of the cho agent file was changed"; hc | grep -E 'parity cho'
