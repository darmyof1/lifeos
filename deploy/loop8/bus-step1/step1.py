#!/usr/bin/env python3
"""step1.py check|install|rollback : the file edits of bus step 1 (APR-0158; handover 56). Called by bus-step1-install.sh and bus-step1-rollback.sh.
Install writes a manifest next to the backup: exactly what it added, removed and edited. Rollback undoes only that: it removes the lines the install added,
puts the removed lines back where they were, undoes the edited sentences and takes the bus tools out of the lists they were added to. Anything changed
since is left alone. If something the install wrote was changed afterwards, rollback stops before it writes anything and says which file.
Exit codes: 0 done, 1 stopped (nothing written)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rules

RULE_NAME = re.compile(r"^- (.*?)(?::|$)")


def rule_name(line):
    m = RULE_NAME.match(line)
    return (m.group(1) if m else line[:50])[:70]


def read_lines(p):
    return open(p, encoding="utf-8").read().split("\n")


def fmt_of(text):
    c = json.loads(text)
    for ind in (2, 1, 4):
        if json.dumps(c, indent=ind) + "\n" == text:
            return ind
    return 2


def transform(agent, text):
    """The edits of bus step 1 on the text of one agent file. Returns (new_text, entry, problems). entry lists what was removed, added and edited (for the manifest).
    Pure: the health check uses it too, to compare a live file with its repo copy plus the bus edits."""
    lines = text.split("\n"); bad = []
    entry = {"removed": [], "added": [], "edited": [], "trailing": 0}
    if agent in rules.LEAVES:
        hits = [i for i, l in enumerate(lines) if l.startswith(rules.LEAVES[agent])]
        if len(hits) != 1:
            return text, None, ["%s: the old Purchases rule is not in the file exactly once (is it on the expected version?)" % agent]
        i = hits[0]
        entry["removed"].append({"anchor": lines[i - 1] if i > 0 else None, "line": lines[i]})
        entry["added"].append(rules.ADDS[agent])
    if agent == "coo":
        hits = [i for i, l in enumerate(lines) if l.startswith(rules.SEND_CALL)]
        if len(hits) != 1:
            return text, None, ["coo: the Send call rule is not in the file exactly once"]
        before = lines[hits[0]]; after = before
        for rx in rules.SEND_CALL_SENTENCES:
            if not rx.search(after):
                return text, None, ["coo: the Send call rule does not hold the expected purchase sentence (changed since the install was written?)"]
            after = rx.sub("", after, count=1)
        entry["edited"].append({"before": before, "after": after})
    out = list(lines)
    k = 0
    while out and out[-1] == "": out.pop(); k += 1
    for r in entry["removed"]: out.remove(r["line"])
    for r in entry["edited"]: out[out.index(r["before"])] = r["after"]
    out += entry["added"]; out += [""] * k
    entry["trailing"] = k
    # after the edits, no rule other than the ones we add may still talk about PURCHASE messages
    left = sorted({rule_name(l) for l in out if re.search(r"\bPURCHASE\b", l) and l not in entry["added"]})
    if left: bad.append("%s: rules that still speak of PURCHASE messages after the edits: %s" % (agent, "; ".join(left)))
    return "\n".join(out), entry, bad


def plan(W):
    """Returns (problems, per-agent plan). Nothing is written."""
    bad, out = [], {}
    for a in rules.ALL_FIVE:
        p = os.path.join(W, a, "AGENTS.md")
        if not os.path.isfile(p):
            bad.append("%s: AGENTS.md missing" % a); continue
        text = open(p, encoding="utf-8").read()
        if any(rules.MARK in l for l in text.split("\n")):
            out[a] = {"already": True}; continue
        if a not in rules.AGENTS:   # the CoS is only scanned: no rule of it may talk about PURCHASE messages
            left = sorted({rule_name(l) for l in text.split("\n") if re.search(r"\bPURCHASE\b", l)})
            if left: bad.append("%s: rules that speak of PURCHASE messages: %s" % (a, "; ".join(left)))
            out[a] = {"removed": [], "added": [], "edited": [], "trailing": 0, "text": text}; continue
        new, entry, probs = transform(a, text)
        bad += probs
        if entry is not None: entry["text"] = new; out[a] = entry
    return bad, out


def check(W, cfgp):
    cfg = json.load(open(cfgp))
    bad, pl = plan(W)
    if not isinstance(cfg.get("plugins", {}).get("entries"), dict):
        bad.append("config: plugins.entries missing")
    for a in rules.AGENTS:
        if a not in cfg.get("agents", {}).get("entries", {}):
            bad.append("config: agent %s missing" % a)
    if bad:
        print("\n".join(bad)); print("Stop. Nothing was changed."); return 1
    for a, e in pl.items():
        if e.get("already"): continue
        for r in e["removed"]: print("%s: rule leaves: %s" % (a, rule_name(r["line"])))
        for r in e["edited"]: print("%s: sentences about PURCHASE messages leave the rule: %s" % (a, rule_name(r["before"])))
        for r in e["added"]: print("%s: rule added: %s" % (a, rule_name(r)))
    print("checks passed")
    return 0


def already(W, cfgp):
    c = json.load(open(cfgp))
    ok = "event-bus" in c["plugins"]["entries"] and all(rules.MARK in open(os.path.join(W, a, "AGENTS.md"), encoding="utf-8").read() for a in rules.AGENTS)
    print("yes" if ok else "no")
    return 0


def install(W, cfgp, bus, manifest_path):
    bad, pl = plan(W)
    if bad:
        print("\n".join(bad)); print("Stop. Nothing was changed."); return 1
    text = open(cfgp, encoding="utf-8").read(); ind = fmt_of(text); c = json.loads(text)
    man = {"version": 1, "config": {}, "agents": {}}
    entry = {"enabled": True, "config": {"dbPath": bus + "/bus.sqlite", "workspaces": W, "types": ["purchase.recorded"], "notifyFile": bus + "/notices.jsonl", "wakeMs": 120000}}
    alert = os.environ.get("LOOP1_ALERT_COMMAND") or os.path.expanduser("~/bin/notify-ceo.sh")   # the phone alert script; without it the bus still works, only no alert goes out
    if os.path.isfile(alert) and os.access(alert, os.X_OK):
        entry["config"]["alertCommand"] = alert
    man["config"]["entry"] = entry; man["config"]["entry_was_there"] = "event-bus" in c["plugins"]["entries"]
    c["plugins"]["entries"]["event-bus"] = entry
    man["config"]["also_allow_added"] = {}; man["config"]["created"] = {}
    for a in rules.AGENTS:
        ae = c["agents"]["entries"][a]
        created = []
        if "tools" not in ae: ae["tools"] = {}; created.append("tools")
        if "alsoAllow" not in ae["tools"]: ae["tools"]["alsoAllow"] = []; created.append("alsoAllow")
        added = [t for t in rules.TOOLS if t not in ae["tools"]["alsoAllow"]]
        ae["tools"]["alsoAllow"] = ae["tools"]["alsoAllow"] + added
        man["config"]["also_allow_added"][a] = added; man["config"]["created"][a] = created
    new_cfg = json.dumps(c, indent=ind) + "\n"
    new_files = {}
    for a, e in pl.items():
        if e.get("already") or a not in rules.AGENTS: continue
        new_files[os.path.join(W, a, "AGENTS.md")] = e["text"]
        man["agents"][a] = {"removed": e["removed"], "added": e["added"], "edited": e["edited"], "trailing": e["trailing"]}
    # write everything only now, after all of it was computed
    for p, t in new_files.items(): open(p, "w", encoding="utf-8").write(t)
    open(cfgp, "w", encoding="utf-8").write(new_cfg)
    json.dump(man, open(manifest_path, "w"), indent=1)
    print("config and rules written (manifest: %s)" % manifest_path)
    return 0


def rollback(W, cfgp, manifest_path):
    man = json.load(open(manifest_path)); stop = []; new_files = {}
    for a, m in man["agents"].items():
        p = os.path.join(W, a, "AGENTS.md"); lines = read_lines(p)
        for l in m["added"]:
            if lines.count(l) != 1: stop.append("%s: the rule the install added was changed or is gone (%s)" % (a, rule_name(l)))
            else: lines.remove(l)
        for e in m["edited"]:
            if lines.count(e["after"]) != 1: stop.append("%s: the edited rule was changed after the install (%s)" % (a, rule_name(e["after"])))
            else: lines[lines.index(e["after"])] = e["before"]
        for r in m["removed"]:
            if r["anchor"] is None: lines.insert(0, r["line"])
            elif lines.count(r["anchor"]) != 1: stop.append("%s: the line before the removed rule changed, so its place is not known (%s)" % (a, rule_name(r["line"])))
            else: lines.insert(lines.index(r["anchor"]) + 1, r["line"])
        new_files[p] = "\n".join(lines)
    text = open(cfgp, encoding="utf-8").read(); ind = fmt_of(text); c = json.loads(text)
    cm = man["config"]
    if "event-bus" in c["plugins"]["entries"]:
        if c["plugins"]["entries"]["event-bus"] != cm["entry"]: stop.append("config: the event-bus entry was changed after the install")
        elif not cm["entry_was_there"]: del c["plugins"]["entries"]["event-bus"]
    for a, added in cm["also_allow_added"].items():
        ae = c["agents"]["entries"].get(a)
        if not ae: stop.append("config: agent %s is gone" % a); continue
        al = ae.get("tools", {}).get("alsoAllow", [])
        ae.setdefault("tools", {})["alsoAllow"] = [t for t in al if t not in added]
        if not ae["tools"]["alsoAllow"] and "alsoAllow" in cm["created"][a]: del ae["tools"]["alsoAllow"]
        if not ae["tools"] and "tools" in cm["created"][a]: del ae["tools"]
    if stop:
        print("\n".join(stop)); print("Stop. Nothing was changed: fix those by hand or ask the planning chat."); return 1
    for p, t in new_files.items(): open(p, "w", encoding="utf-8").write(t)
    open(cfgp, "w", encoding="utf-8").write(json.dumps(c, indent=ind) + "\n")
    print("rollback written")
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "check": sys.exit(check(sys.argv[2], sys.argv[3]))
    if cmd == "already": sys.exit(already(sys.argv[2], sys.argv[3]))
    if cmd == "install": sys.exit(install(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5]))
    if cmd == "rollback": sys.exit(rollback(sys.argv[2], sys.argv[3], sys.argv[4]))
    sys.exit(2)
