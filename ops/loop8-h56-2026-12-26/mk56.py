#!/usr/bin/env python3
"""mk56.py <name> <port> : builds the scratch copy of the LIVE layout ~/scratch56-<name> (handover 56, scratch only): live agent files, live config structure
(tokens replaced, Slack and bindings removed, every live path pointed into the scratch folder), the live plugins ceo-ledger, send-log and gate-plugin (code only),
synthetic state files with the live FILE NAMES and topic COLUMNS (never a live line), placeholder IDENTITY, SOUL and USER files. Nothing is written outside the
scratch folder. Live files are read, never printed. The scratch gateway has its own port and its own HOME, so the live plugins write into the scratch folder.
The bus is NOT installed here: bus-step1-install.sh does that (see inst56.sh)."""
import json, os, re, shutil, subprocess, sys
NAME, PORT = sys.argv[1], int(sys.argv[2]); H = os.path.expanduser("~"); S = H + "/scratch56-" + NAME
HM = S + "/home"; L = HM + "/loop1"; STATE = L + "/state"; W = L + "/workspaces"; LIVE = H + "/loop1"
AG = ["coo", "cos", "cho", "cfo", "clo"]
shutil.rmtree(S, ignore_errors=True); os.makedirs(STATE + "/extensions"); os.makedirs(L + "/bus"); os.makedirs(L + "/backups"); os.makedirs(HM + "/bin")
c = json.load(open(LIVE + "/state/openclaw.json"))   # read only, never printed
c.pop("channels", None); c.pop("bindings", None)
c["gateway"]["port"] = PORT; c["gateway"]["auth"]["token"] = "scratch56-" + os.urandom(6).hex()
c["plugins"]["entries"].pop("slack", None)
def repath(o):
    if isinstance(o, dict): return {k: repath(v) for k, v in o.items()}
    if isinstance(o, list): return [repath(v) for v in o]
    if isinstance(o, str): return o.replace(LIVE, L)
    return o
c = repath(c)
for k, v in c["agents"]["entries"].items():
    v["workspace"] = W + "/" + k
    if "agentDir" in v: v["agentDir"] = STATE + "/agents/" + k + "/agent"; os.makedirs(v["agentDir"], exist_ok=True)
    if k not in AG:   # other agents of the live config (the config refers to them): empty synthetic workspace, no state
        os.makedirs(W + "/" + k, exist_ok=True); open(W + "/" + k + "/AGENTS.md", "w").write("# AGENTS.md - unused in this scratch\n")
json.dump(c, open(STATE + "/openclaw.json", "w"), indent=2); open(STATE + "/openclaw.json", "a").write("\n")
left = [p for p in re.findall(r'"[^"]*(/home/ubuntu[^"]*)"', open(STATE + "/openclaw.json").read()) if not p.startswith(L)]
print("config strings that still name a /home/ubuntu path outside the scratch folder:", len(left))
for p in ("ceo-ledger", "send-log", "gate-plugin"): shutil.copytree(LIVE + "/state/extensions/" + p, STATE + "/extensions/" + p, symlinks=True)
# the live plugins use os.homedir() and the state folder: both are inside the scratch folder now
for a in AG:
    w = W + "/" + a; os.makedirs(w + "/state"); os.makedirs(w + "/memory", exist_ok=True)
    shutil.copy(LIVE + "/workspaces/" + a + "/AGENTS.md", w + "/AGENTS.md")
    open(w + "/IDENTITY.md", "w").write("# IDENTITY\nSynthetic scratch agent %s of LifeOS (handover 56 test).\n" % a)
    open(w + "/SOUL.md", "w").write("# SOUL\nPlain, short, honest answers. Synthetic scratch.\n")
    open(w + "/USER.md", "w").write("# USER\nThe CEO (synthetic test persona). Timezone AST.\n")
    subprocess.run(["git", "init", "-q", w], check=True); subprocess.run(["git", "-C", w, "add", "-A"], check=True)
    subprocess.run(["git", "-C", w, "-c", "user.name=scratch", "-c", "user.email=scratch@localhost", "commit", "-q", "-m", "scratch start"], check=True)
# state: the live file names (not test-*, not send logs), header-only synthetic contents; topic indexes with the live file names and column layouts
counts = {}
for a in AG:
    names = [n for n in sorted(os.listdir(LIVE + "/workspaces/%s/state" % a)) if not n.startswith("test-") and not n.startswith("send-log-") and n != "topics.md"]
    for n in names:
        open("%s/%s/state/%s" % (W, a, n), "w").write("part,date\n" if n.endswith(".csv") else "# %s (synthetic seed)\n" % n[:-3])
    counts[a] = len(names)
    tp = LIVE + "/workspaces/%s/state/topics.md" % a
    if os.path.exists(tp):
        out = ["# topics (synthetic copy of the live layout)"]
        for l in open(tp, encoding="utf-8"):
            f = [x.strip() for x in l.split("|")]
            if len(f) >= 3 and f[1].startswith("state/") and not os.path.basename(f[1]).startswith("test-"):
                out.append("%s | %s | %s | 2026-11-01" % (os.path.basename(f[1]).rsplit(".", 1)[0].replace("-", " "), f[1], f[2]))
        open("%s/%s/state/topics.md" % (W, a), "w").write("\n".join(out) + "\n")
ec = W + "/clo/state/ecommerce-purchases.md"
if os.path.exists(ec):   # the live file keeps its column row; the scratch one gets the same row (layout only)
    cols = [x.strip() for x in re.findall(r"ecommerce purchases \| state/ecommerce-purchases.md \| ([^|]*) \|", open(W + "/clo/state/topics.md").read())]
    if cols: open(ec, "w").write("# Ecommerce purchases (synthetic seed)\nColumns: " + " | ".join(x.strip() for x in cols[0].split(",")) + "\n")
hdr = [l for l in open(LIVE + "/workspaces/cos/state/calendar-journal.md", encoding="utf-8") if l.startswith("#") or l.startswith("name |")][:2]
open(W + "/cos/state/calendar-journal.md", "w").write("".join(hdr) + "SEED - Review - 12012026-0001 | 2026-12-01 09:00 | 2026-12-01 10:00 | written | seed-run | seed-evt-01 | CEO\n")
open(W + "/cfo/state/budget.md", "w").write("# budget (synthetic seed)\n2026-10-22 | weekly grocery budget | standing | 150 DOP | run: seed-run | event: seed-evt-02\n")
open(W + "/clo/state/lifestyle.md", "w").write("# lifestyle (synthetic seed)\n2026-10-14 | Bird Feeder | paid purchase | 220 DOP | run: seed-run | event: seed-evt-03\n")
# the phone alert in scratch is a recorder (the real alert script is never called by a test)
open(HM + "/bin/notify-recorder.sh", "w").write('#!/bin/bash\necho "$(date +%s)|$1|$2" >> "' + S + '/alerts-recorded.txt"\n'); os.chmod(HM + "/bin/notify-recorder.sh", 0o755)
os.symlink(H + "/work56", HM + "/lifeos-ro")
shutil.rmtree(S + "/seed", ignore_errors=True)
for a in AG: shutil.copytree(W + "/" + a + "/state", S + "/seed/" + a)
print("built", NAME, PORT, "state file counts", counts)
