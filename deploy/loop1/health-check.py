#!/usr/bin/env python3
"""Loop 1 and Loop 2 health check. Standard library only. Run on the Oracle VM as the ubuntu user.

  python3 ~/loop1/health-check.py          offline checks: no model calls, no gateway changes
  python3 ~/loop1/health-check.py --live   offline checks, plus one cheap CoS turn and one refused CFO-to-CHO send

Each check prints PASS, WARN, FAIL or INFO, with the incident it would have caught.
Exit code 1 if any check FAILs. The script never reads or prints a key or a gateway token.
"""
import datetime
import glob
import hashlib
import json
import os
import shutil
import subprocess
import sys

HOME = os.path.expanduser("~")
STATE = os.path.join(HOME, "loop1", "state")
WS = os.path.join(HOME, "loop1", "workspaces")
ENV = dict(os.environ, OPENCLAW_STATE_DIR=STATE, OPENCLAW_CONFIG_PATH=os.path.join(STATE, "openclaw.json"))
PINNED = "2026.10.5"
MODEL = "openai/gpt-6-luna"
AGENTS = ["coo", "cho", "cos", "cfo", "clo"]
SEND = {"coo": ["cfo", "cho", "clo", "cos"], "cho": ["coo", "cos"], "cos": ["cho", "coo"], "cfo": ["coo", "cos"], "clo": ["coo", "cos"]}
BANNER = ("OpenClaw ", "│", "◇", "Dry run", "Applied ")
results = []


def rec(status, name, detail="", incident=""):
    results.append((status, name, detail, incident))


def run(args, timeout=120):
    try:
        p = subprocess.run(args, env=ENV, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout + p.stderr
    except (OSError, subprocess.TimeoutExpired) as e:
        return 99, str(e)


def clean(out):
    keep = [l for l in out.splitlines() if l.strip() and not l.lstrip().startswith(BANNER)]
    return "\n".join(keep).strip()


def cfg(path):
    rc, out = run(["openclaw", "config", "get", path])
    text = clean(out)
    if not text or "unset" in text or "not found" in text:
        return None
    try:
        return json.loads(text)
    except ValueError:
        return text


def js(args, timeout=120):
    rc, out = run(args, timeout)
    try:
        return json.loads(clean(out))
    except ValueError:
        return None


def git_deleted_lines(path):
    rc, out = run(["git", "-C", path, "diff", "--numstat", "HEAD", "--", "state"])
    total = 0
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1].isdigit():
            total += int(parts[1])
    return total


# 1. Environment and version
rc, out = run(["openclaw", "config", "file"])
rec("PASS" if "loop1" in out else "FAIL", "state folder is the Loop 1 folder", clean(out)[:120],
    "default ~/.openclaw folder used by mistake")
rc, out = run(["openclaw", "--version"])
rec("PASS" if PINNED in out else "FAIL", "OpenClaw pinned version", out.strip()[:80], "unpinned upgrade mid-test")
rc, out = run(["openclaw", "config", "validate"])
rec("PASS" if rc == 0 and "Config valid" in out else "FAIL", "config validates", clean(out)[:120],
    "patch with a bad key or a missing file")

# 2. Gateway process
rc, out = run(["pgrep", "-af", "openclaw.*gateway"])
procs = [l for l in out.splitlines() if l.strip() and (" gateway run" in l or "openclaw-gateway" in l or " gateway --port" in l) and "bash -c" not in l and "pgrep" not in l]
if len(procs) == 1:
    rec("PASS", "gateway running exactly once", "1 process")
elif not procs:
    rec("WARN", "gateway running exactly once", "gateway stopped (fine offline; --live needs it running)")
else:
    rec("FAIL", "gateway running exactly once", str(len(procs)) + " processes", "two gateways on one state folder")

# 3. Settings that must hold for Loop 1
def want(name, path, expected, incident):
    got = cfg(path)
    rec("PASS" if got == expected else "FAIL", name, path + " = " + repr(got), incident)


want("cron scheduler off (heartbeats off)", "cron.enabled", False, "heartbeat job ran unplanned")
want("gateway mode local", "gateway.mode", "local", "gateway refused to start")
want("tool profile messaging", "tools.profile", "messaging", "agents gained shell or other tools")
want("memory search off", "memory.search.enabled", False, "embeddings sent outside the privacy gate (ADR-0003)")
want("dreaming off", "plugins.entries.memory-core.config.dreaming.enabled", False, "nightly model calls nobody asked for")

model_cfg = cfg("agents.defaults.model") or {}
primary = model_cfg.get("primary") if isinstance(model_cfg, dict) else model_cfg
rec("PASS" if primary == MODEL else "FAIL", "default model", "primary = " + repr(primary), "a different model billed")
utility = cfg("agents.defaults.utilityModel")
rec("PASS" if utility == MODEL else "FAIL", "utility model", "utilityModel = " + repr(utility),
    "side calls billed to another model (SPK-04)")

models = cfg("agents.defaults.models") or {}
runtime = ((models.get(MODEL) or {}).get("agentRuntime") or {}).get("id") if isinstance(models, dict) else None
rec("PASS" if runtime == "openclaw" else "FAIL", "runtime pinned to openclaw for " + MODEL,
    "agentRuntime.id = " + repr(runtime), "harness changed during tests (P-30)")

# 4. Agent-to-agent and sessions
ata = cfg("tools.agentToAgent") or {}
allow = ata.get("allow") if isinstance(ata, dict) else None
rec("PASS" if isinstance(ata, dict) and ata.get("enabled") is True and sorted(allow or []) == sorted(AGENTS) else "FAIL",
    "agent-to-agent enabled and limited to the five agents", "allow = " + repr(allow),
    "agent pair outside the approved list")
want("sessions visibility agent", "tools.sessions.visibility", "agent", "one agent reads another agent's transcript")
sub = cfg("agents.defaults.subagents") or {}
ok_sub = isinstance(sub, dict) and sub.get("maxSpawnDepth") == 1 and sub.get("maxChildrenPerAgent") == 2 \
    and sub.get("runTimeoutSeconds") == 120
rec("PASS" if ok_sub else "FAIL", "sub-agent limits (depth 1, 2 children, 120 s)", json.dumps(sub)[:120],
    "runaway sub-agent chain")

def log_policy_hits(needle, lines):
    """Count log lines holding needle. The tools-policy line about agent coo is skipped:
    the COO is read-only on purpose (APR-0137, APR-0138); lines for any other agent still count."""
    import re
    if needle == "tools policy: profile":
        coo = re.compile(r'agent \\?"coo\\?"')
        return sum(1 for l in lines if needle in l and not coo.search(l))
    return sum(1 for l in lines if needle in l)

def purchase_landing_status(send_lines, budget_lines, today, days=7, since=None):
    """APR-0153 part E: counts only. Sent = lines of the COO send log for the last `days` days with 'coo -> cfo' and 'ok'
    (the send log keeps no message text, so every COO to CFO send counts; a PURCHASE message is the usual one).
    Landed = lines of the CFO's state/budget.md in the same days that hold an event ID (the words "event ID", or an ID such as run-clo-01: the CFO writes either form). WARN when more were sent than landed.
    Nothing from a line is returned except the two counts."""
    import datetime
    import re
    EVENT_ID_RE = re.compile(r"[A-Za-z0-9-]+-(?:coo|cho|clo|cfo|cos)-\d{2}\b")
    first = today - datetime.timedelta(days=days - 1)
    if since is not None and since > first:
        first = since  # the days before the check existed are not judged (the send log cannot tell a PURCHASE from another COO to CFO send)

    def day_of(line):
        try:
            return datetime.date.fromisoformat(line.strip()[:10])
        except ValueError:
            return None
    sent = 0
    for l in send_lines:
        parts = [x.strip() for x in l.split(" | ")]
        d = day_of(l)
        if d is not None and first <= d <= today and len(parts) >= 5 and parts[1] == "send" and parts[2] == "coo -> cfo" and parts[4] == "ok":
            sent += 1
    landed = 0
    for l in budget_lines:
        d = day_of(l)
        if d is not None and first <= d <= today and (EVENT_ID_RE.search(l) or "event ID" in l):
            landed += 1
    detail = "COO sends to the CFO in the last %d days: %d; CFO budget lines with an event ID: %d" % (days, sent, landed)
    if sent > landed:
        return "WARN", detail
    return "PASS", detail


def topic_index_status(names, index_text):
    """APR-0142: every file in a chief state folder (except topics.md) has a line in state/topics.md that names it.
    Takes file NAMES and the index text only. Returns (status, detail, missing names)."""
    lines = (index_text or "").splitlines()
    missing = [n for n in sorted(names) if n != "topics.md" and not any(n in l for l in lines)]
    if index_text is None:
        return "WARN", "state/topics.md missing", missing
    return ("PASS", "%d file(s) indexed" % len([n for n in names if n != "topics.md"]), []) if not missing else \
        ("WARN", "%d file(s) without an index line" % len(missing), missing)

def bot_thread_mention_status(accounts, expected):
    """APR-0143: requireMentionInBotThreads must be false on each expected Slack account. Reads only that key (true/false/unset).
    Returns (status, detail); the detail holds counts and account labels only."""
    bad = []
    for a in expected:
        ac = accounts.get(a) if isinstance(accounts, dict) else None
        if not isinstance(ac, dict) or ac.get("requireMentionInBotThreads") is not False:
            bad.append(a)
    n = len(expected) - len(bad)
    if not bad:
        return "PASS", "false for %d of %d accounts" % (n, len(expected))
    return "WARN", "false for %d of %d accounts; unset or true: %s" % (n, len(expected), ", ".join(bad))

def coo_tools_status(also, fs):
    """APR-0137: the COO has exactly one file tool (read), confined to its own workspace; no write, edit or apply_patch."""
    only = fs.get("workspaceOnly") if isinstance(fs, dict) else None
    if sorted(also or []) != ["read"]:
        return "FAIL", "alsoAllow = " + repr(also)
    if only is not True:
        return "FAIL", "alsoAllow = [read] but workspaceOnly = " + repr(only)
    return "PASS", "alsoAllow = [read], workspaceOnly = true (no write, edit or apply_patch)"


_bus_on = cfg("plugins.entries.event-bus.enabled") in (True, "true")
BUS_TOOLS = ["bus_publish", "bus_read", "bus_finish"]
BUS_AGENTS = ["coo", "cho", "cfo", "clo"]
for a in AGENTS:
    s = cfg("agents.entries." + a + ".tools.agentToAgent.send")
    rec("PASS" if sorted(s or []) == sorted(SEND[a]) else "FAIL", a + " send list",
        "send = " + repr(s), "send list drifted from APR-0044 routing")
    also_all = cfg("agents.entries." + a + ".tools.alsoAllow") or []
    fs = cfg("agents.entries." + a + ".tools.fs") or {}
    also = [t for t in also_all if not (_bus_on and a in BUS_AGENTS and t in BUS_TOOLS)]   # the bus tools are the only addition the bus step makes (APR-0158)
    if _bus_on and a in BUS_AGENTS:
        rec("PASS" if all(t in also_all for t in BUS_TOOLS) else "FAIL", a + " has the three bus tools", "alsoAllow holds %d of %d bus tools" % (sum(t in also_all for t in BUS_TOOLS), len(BUS_TOOLS)), "bus plugin on but an agent cannot call it (APR-0158)")
    if a == "coo":
        st, det = coo_tools_status(also, fs)
        rec(st, "coo read-only, own workspace", det, "COO tools drifted from read-only, workspace-only (APR-0137)")
    else:
        good = sorted(also) == ["edit", "read", "write"] and isinstance(fs, dict) and fs.get("workspaceOnly") is True
        rec("PASS" if good else "FAIL", a + " file tools limited to workspace",
            "alsoAllow = " + repr(also) + ", workspaceOnly = " + repr(fs.get("workspaceOnly") if isinstance(fs, dict) else None),
            "agent cannot write its state, or can read outside its workspace")

def workspace_confined_status(tools_by_agent):
    """Loop 7 (APR-0125). tools_by_agent: {agent id: that agent's tools block (dict) or None}.
    PASS when every agent that has file tools (read, write or edit in alsoAllow) has tools.fs.workspaceOnly true,
    or has no file tools; FAIL when it is false or missing. An agent whose entry is missing counts as FAIL.
    Returns (status, detail)."""
    bad, parts = [], []
    for a in sorted(tools_by_agent):
        t = tools_by_agent[a]
        if not isinstance(t, dict):
            bad.append(a)
            parts.append(a + ": no tools block")
            continue
        also = t.get("alsoAllow") or []
        has_files = bool(set(also) & {"read", "write", "edit"})
        fs = t.get("fs")
        only = fs.get("workspaceOnly") if isinstance(fs, dict) else None
        if not has_files:
            parts.append(a + ": no file tools")
        elif only is True:
            parts.append(a + ": confined")
        else:
            bad.append(a)
            parts.append(a + ": workspaceOnly = " + repr(only))
    return ("FAIL" if bad else "PASS"), "; ".join(parts)


_confine_status, _confine_detail = workspace_confined_status(
    {a: cfg("agents.entries." + a + ".tools") for a in ("cho", "cos", "cfo", "clo")})
rec(_confine_status, "file tools of the CHO, CoS, CFO and CLO are confined to their workspace", _confine_detail,
    "agent can read or write outside its workspace (SPK-03, APR-0124)")

# 5. Agents and workspaces
agent_rows = js(["openclaw", "agents", "list", "--json"]) or []
if isinstance(agent_rows, dict):
    agent_rows = agent_rows.get("agents", [])
by_id = {r.get("id"): r for r in agent_rows if isinstance(r, dict)}
for a in AGENTS:
    r = by_id.get(a, {})
    w = os.path.join(WS, a)
    problems = []
    if r.get("model") != MODEL:
        problems.append("model " + repr(r.get("model")))
    if not os.path.isdir(w):
        problems.append("workspace missing")
    if os.path.exists(os.path.join(w, "BOOTSTRAP.md")):
        problems.append("BOOTSTRAP.md still present")
    try:
        text = open(os.path.join(w, "AGENTS.md"), encoding="utf-8").read()
    except OSError:
        text = ""
        problems.append("AGENTS.md missing")
    _first = "v1.0" if a == "clo" else "v1.2"  # the CLO was created in Loop 7 at v1.0
    if "instruction set " + _first not in text:
        problems.append("instructions older than " + _first)
    rc, log = run(["git", "-C", w, "log", "-1", "--pretty=%s", "--", "AGENTS.md"])
    if "Loop 1 instructions" not in log and "Loop 7 instructions" not in log and "Loop 8 topic rule" not in log and "Loop 8 domain rule" not in log and "Loop 8 non-blocking" not in log and "Loop 8 currency rule" not in log and "Loop 8 purchase rule" not in log and "Loop 8 defect fix" not in log and "Loop 8 CFO reply" not in log and "Loop 8 P-60 wording" not in log and "Loop 8 CFO paid per status" not in log and "Loop 8 COO send call" not in log:
        problems.append("instruction commit missing")
    rec("PASS" if not problems else "FAIL", "workspace ready: " + a, "; ".join(problems) or "ok",
        "agent started without its instructions")

for a in ["cos", "cho", "cfo", "clo"]:
    n = git_deleted_lines(os.path.join(WS, a))
    rec("PASS" if n == 0 else "FAIL", "state append-only: " + a, str(n) + " line(s) removed from state/ since last commit",
        "journal edited in place (APR-0058)")

# 6. Slack multi-account and channel configuration
slack_accounts = cfg("channels.slack.accounts") or {}
expected_slack = ["default", "cho", "cos", "cfo", "clo"]
acc_ok = True
users_ok = True
acc_details = []
user_details = []

for s_acc in expected_slack:
    ac = slack_accounts.get(s_acc) if isinstance(slack_accounts, dict) else None
    if not isinstance(ac, dict) or not ac.get("enabled") or ac.get("mode") != "socket":
        acc_ok = False
        acc_details.append(s_acc + " not enabled/socket")
    channels = (ac.get("channels") or {}) if isinstance(ac, dict) else {}
    if not channels:
        users_ok = False
        user_details.append(s_acc + " has no channels")
    else:
        for ch_id, ch_cfg in channels.items():
            u_list = ch_cfg.get("users") if isinstance(ch_cfg, dict) else None
            if not isinstance(u_list, list) or len(u_list) == 0 or not ch_cfg.get("enabled"):
                users_ok = False
                user_details.append(s_acc + " missing users")

rec("PASS" if acc_ok else "FAIL", "slack accounts configured (5 accounts)",
    "ok (default, cho, cos, cfo, clo)" if acc_ok else "; ".join(acc_details),
    "slack app configuration incomplete or not socket mode")
_st, _det = bot_thread_mention_status(slack_accounts, expected_slack)
rec(_st, "slack bot-thread mention: requireMentionInBotThreads false for 5 of 5 accounts", _det,
    "threads under a bot message need an @mention again (APR-0143)")
rec("PASS" if users_ok else "FAIL", "slack channel users allowlists",
    "ok (explicit users list in all channels)" if users_ok else "; ".join(user_details),
    "control commands unauthorized (/new refused)")

if len(procs) == 1:
    st_raw = js(["openclaw", "channels", "status", "--json"]) or {}
    s_accs = st_raw.get("channelAccounts", {}).get("slack", []) if isinstance(st_raw, dict) else []
    conn_map = {a.get("accountId"): (a.get("running") and a.get("connected")) for a in s_accs if isinstance(a, dict)}
    all_conn = all(conn_map.get(k) for k in expected_slack)
    rec("PASS" if all_conn else "FAIL", "slack accounts connected (5 accounts)",
        "5 connected" if all_conn else f"connected: {[k for k, v in conn_map.items() if v]}",
        "slack socket mode connection lost")
elif not procs:
    rec("WARN", "slack accounts connected (5 accounts)", "gateway stopped (fine offline; --live needs it running)")
else:
    rec("WARN", "slack accounts connected (5 accounts)", str(len(procs)) + " gateways running")

# 7. Log scan for known error strings
today = datetime.date.today().isoformat()
logpath = os.path.join(os.environ.get("LOOP1_LOG_DIR", "/tmp/openclaw"), "openclaw-" + today + ".log")
if os.path.exists(logpath):
    with open(logpath, encoding="utf-8", errors="replace") as fh:
        tail = fh.readlines()[-4000:]
    patterns = [
        ("database integrity verification failed", "FAIL", "state database damaged"),
        ("gateway cron.list requires credentials", "FAIL", "gateway calls without a token"),
        ("tools policy: profile", "WARN", "file tools missing alsoAllow (2026-10-22 incident)"),
        ("memory] sync failed", "WARN", "memory sync failing (should be off)"),
        ("Path escapes sandbox root", "WARN", "expected only in the outside-path test"),
        ("Agent-to-agent messaging denied", "WARN", "expected only in the refused-send test"),
    ]
    for needle, status, why in patterns:
        hits = log_policy_hits(needle, tail)
        rec("PASS" if hits == 0 else status, "log: " + needle, str(hits) + " line(s) in the last 4000", why)

    # /new control-command-unauthorized: ignore refusals logged before 2026-10-24 19:19 (pre-fix)
    cutoff = "2026-10-24T19:19:00"
    unauth_hits = 0
    for l in tail:
        if "control-command-unauthorized" in l:
            try:
                e = json.loads(l)
                if e.get("time", "") >= cutoff:
                    unauth_hits += 1
            except Exception:
                if cutoff in l or l > cutoff:
                    unauth_hits += 1
    rec("PASS" if unauth_hits == 0 else "WARN", "log: control-command-unauthorized",
        str(unauth_hits) + " line(s) in window (post-19:19)", "/new refused (control command unauthorized)")

    # Known OpenClaw startup warning (2026-10-23): one per gateway start, from per-agent session-store maintenance.
    # INFO while it stays at one per start; WARN if it repeats, which could mean listeners growing at runtime.
    starts = sum(1 for l in tail if "startup phase: ready" in l)
    warns = sum(1 for l in tail if "MaxListenersExceededWarning" in l)
    if warns == 0:
        rec("PASS", "log: MaxListenersExceededWarning", "0 line(s)")
    elif warns <= starts:
        rec("INFO", "log: MaxListenersExceededWarning", "{} warning(s), {} gateway start(s): known startup warning".format(warns, starts))
    else:
        rec("WARN", "log: MaxListenersExceededWarning", "{} warning(s), {} gateway start(s)".format(warns, starts),
            "more warnings than gateway starts: listeners may be growing")
else:
    rec("WARN", "log file for today", "no " + logpath + " yet", "no gateway has run today")

# 8. Disk and spend
total, used, free = shutil.disk_usage(HOME)
free_pct = free * 100.0 / total
rec("PASS" if free_pct >= 15 else ("WARN" if free_pct >= 5 else "FAIL"), "disk free space",
    "{:.0f}% free".format(free_pct), "disk full stops writes")
rec("INFO", "OpenAI spend", "not automated: check usage page for life-os key ($5/mo enforced, APR-0056)")

# 7b. Loop 2 (APR-0078, APR-0086, APR-0089 to APR-0091). Read-only: no model calls, no changes.
import re
import calendar
import time
rc, out = run(["pgrep", "-af", "openclaw.*gateway"])
gw = [l for l in out.splitlines() if (" gateway run" in l or "openclaw-gateway" in l or " gateway --port" in l) and "bash -c" not in l and "pgrep" not in l]
rec("PASS" if len(gw) == 1 else "FAIL", "gateway: exactly one process", "%d process(es)" % len(gw), "two gateways fight over Slack")
rc, out = run(["systemctl", "--user", "is-active", "openclaw-loop1-gateway"])
rec("PASS" if out.strip() == "active" else "FAIL", "gateway service active (systemd user)", out.strip(), "gateway not kept alive")
rc, cron = run(["crontab", "-l"])
lines = cron.splitlines()
sync = [l for l in lines if "gcal_sync_cron.sh" in l]
if any(l.startswith("*/5 ") for l in sync):
    rec("PASS", "calendar cron line present and active", "*/5 ... gcal_sync_cron.sh", "no push to Google")
elif sync:
    rec("WARN", "calendar cron line is commented out", "paused: normal during a scenario run only", "cron left paused after a run")
else:
    rec("FAIL", "calendar cron line missing", "", "no push to Google")
rec("PASS" if any("stress-ng" in l and not l.startswith("#") for l in lines) else "WARN", "CEO stress-ng cron line present", "",
    "unrelated cron line removed by a pause/resume sed")
rec("PASS" if any(l.startswith("0 5 ") and "daily-reset-report" in l for l in lines) else "FAIL", "05:00 reset report cron present", "", "P-36 report missing")


def cron_ledger_status(cron_lines):
    # APR-0108: the calendar-job cron line carries --require-ceo-ledger for both ledgers
    sync = [l for l in cron_lines if "gcal_sync_cron.sh" in l]
    active = [l for l in sync if not l.lstrip().startswith("#")]
    if active:
        l = active[0]
        if l.count("--require-ceo-ledger") == 2 and "scenario-ledger.jsonl" in l and "slack-ledger.jsonl" in l:
            return "PASS", "both ledgers"
        return "FAIL", "the active calendar cron line lacks --require-ceo-ledger for both ledgers"
    if sync:
        return "INFO", "calendar cron line is paused (normal during a scenario run only)"
    return "FAIL", "calendar cron line missing"


def bus_store_status(counts):
    """APR-0158 bus store: counts is None (no store: not installed), or a dict with integrity ('ok' or text), stale (events unfinished for over 15 minutes),
    failed and failed_without_notice. Returns (status, detail)."""
    if counts is None:
        return "INFO", "no bus store (bus not installed)"
    if counts.get("integrity") != "ok":
        return "FAIL", "store integrity check says: %s" % str(counts.get("integrity"))[:60]
    if counts.get("failed_without_notice", 0) > 0:
        return "FAIL", "%d failed events have no notice" % counts["failed_without_notice"]
    if counts.get("stale", 0) > 0:
        return "FAIL", "%d events unfinished for over 15 minutes" % counts["stale"]
    return "PASS", "%d events, %d failed (each with a notice)" % (counts.get("events", 0), counts.get("failed", 0))


def bus_counts(path, now_ms):
    """Reads the bus store read-only. None when the file is absent."""
    import sqlite3
    if not os.path.isfile(path):
        return None
    c = None
    try:
        c = sqlite3.connect("file:%s?mode=ro" % path, uri=True, timeout=10)
        r = {"integrity": c.execute("pragma integrity_check").fetchone()[0]}
        r["events"] = c.execute("select count(*) from events").fetchone()[0]
        r["failed"] = c.execute("select count(*) from events where state='failed'").fetchone()[0]
        r["stale"] = c.execute("select count(*) from events where state in ('accepted','delivered') and ts < ?", (now_ms - 15 * 60 * 1000,)).fetchone()[0]
        r["failed_without_notice"] = c.execute("select count(*) from events e where state='failed' and not exists (select 1 from notices n where n.event_id = e.id)").fetchone()[0]
        return r
    except Exception as e:
        return {"integrity": "unreadable: %s" % type(e).__name__}
    finally:
        if c is not None: c.close()


def bus_lines_status(db_path, ws_root):
    """APR-0162 (handover 56): every line the bus wrote (event done) must be in its file exactly once. The store is read-only. Returns (status, detail):
    INFO without a store, FAIL when a line is missing or doubled (event IDs only, never a line), else PASS."""
    import sqlite3
    if not os.path.isfile(db_path):
        return "INFO", "no bus store (bus not installed)"
    c = None
    try:
        c = sqlite3.connect("file:%s?mode=ro" % db_path, uri=True, timeout=10)
        rows = c.execute("select w.event_id, w.agent, w.file, w.line from writes w join events e on e.id = w.event_id where w.done = 1 and e.state = 'done'").fetchall()
    except Exception as e:
        return "FAIL", "bus store unreadable: %s" % type(e).__name__
    finally:
        if c is not None: c.close()
    cache, missing, doubled = {}, [], []
    for event_id, agent, f, line in rows:
        key = (agent, f)
        if key not in cache:
            try:
                with open(os.path.join(ws_root, agent, "state", f), encoding="utf-8", errors="replace") as fh:
                    cache[key] = fh.read().split("\n")
            except OSError:
                cache[key] = []
        n = cache[key].count(line)
        if n == 0: missing.append(event_id)
        elif n > 1: doubled.append(event_id)
    if missing or doubled:
        return "FAIL", "%d bus lines missing (events: %s), %d doubled (events: %s)" % (len(missing), ", ".join(sorted(set(missing))[:5]) or "-", len(doubled), ", ".join(sorted(set(doubled))[:5]) or "-")
    return "PASS", "%d bus lines checked, all present once" % len(rows)


def landing_check_wanted(bus_on):
    """APR-0162: the purchase landing counter counts every COO to CFO send, so with purchases on the bus it would warn for no reason. The bus line check replaces it."""
    return not bus_on


def backup_age_status(newest_mtime, now, max_days=8):
    # Loop 4 (APR-0117): the newest local backup archive is younger than max_days. INFO while no backup exists yet.
    if newest_mtime is None:
        return "INFO", "no backup archive yet"
    age = (now - newest_mtime) / 86400.0
    if age < 0:
        return "WARN", "newest backup is dated in the future (check the clock)"
    if age < max_days:
        return "PASS", "newest backup is {:.1f} days old".format(age)
    return "WARN", "newest backup is {:.1f} days old (limit {} days)".format(age, max_days)


def compact_log_status(lines, now):
    # Loop 6 (APR-0121): the newest COO compaction run (execute mode; compacted, nothing to compact, or skipped by its own rule) is younger
    # than 36 hours. INFO before the first run, WARN when the newest run is older or ended in an error or a refusal.
    # Log line: "YYYY-MM-DD HH:MM:SS AST mode=execute result=<result> ..." (AST is UTC-4 all year).
    best = None
    for raw in lines:
        parts = raw.split()
        if len(parts) < 5 or parts[2] != "AST" or parts[3] != "mode=execute" or not parts[4].startswith("result="):
            continue
        try:
            t = calendar.timegm(time.strptime(parts[0] + " " + parts[1], "%Y-%m-%d %H:%M:%S")) + 4 * 3600
        except ValueError:
            continue
        if best is None or t >= best[0]:
            best = (t, parts[4][7:])
    if best is None:
        return "INFO", "no COO compaction run yet (first one is due at 05:25 AST)"
    age = (now - best[0]) / 3600.0
    if age < 0:
        return "WARN", "newest COO compaction run is dated in the future (check the clock)"
    if best[1] not in ("compacted", "no-compaction-needed", "skipped"):
        return "WARN", "newest COO compaction run ended with '{}' {:.1f} hours ago".format(best[1][:20], age)
    if age < 36:
        return "PASS", "newest COO compaction run: {} {:.1f} hours ago".format(best[1], age)
    return "WARN", "newest COO compaction run is {:.1f} hours old (limit 36)".format(age)


def plugin_inspect_status(text):
    # APR-0107: the CEO ledger plugin is enabled and has no capabilities (hook-only)
    t = (text or "").lower()
    if not t.strip() or "not found" in t:
        return "FAIL", "plugin missing"
    if "status: enabled" not in t:
        return "FAIL", "plugin not enabled"
    if "non-capability" in t and "capability mode: none" in t:
        return "PASS", "enabled, hook-only"
    return "WARN", "plugin shape changed"


def gate_plugin_status(inspect_text, mode):
    # Loop 5 (APR-0119): the privacy gate plugin is loaded and in shadow mode. FAIL if missing or not enabled, WARN in enforce
    # (it would block turns) or when the mode is neither shadow nor enforce.
    t = (inspect_text or "").lower()
    if not t.strip() or "not found" in t:
        return "FAIL", "gate plugin missing"
    if "status: enabled" not in t and "status: loaded" not in t:
        return "FAIL", "gate plugin not enabled"
    m = "shadow" if mode in (None, "") else str(mode)
    if m == "shadow":
        return "PASS", "loaded, mode shadow (blocks nothing)"
    if m == "enforce":
        return "WARN", "loaded, mode ENFORCE: it blocks turns"
    return "WARN", "loaded, mode value not understood: " + m[:20]


def policy_value_status(value, allowed):
    # Loop 5 (APR-0119): INFO line for a value read from the repo policy copy; WARN when it is not one of the allowed words.
    if value in allowed:
        return "INFO", value
    return "WARN", "'{}' is not one of {} (the job falls back to its safe side)".format(str(value)[:20], "/".join(allowed))


def policy_line(path, key):
    try:
        with open(path, encoding="utf-8") as fh:
            for raw in fh:
                if raw.startswith(key + ":"):
                    return raw.split(":", 1)[1].split("#", 1)[0].strip().strip("\"'").strip()
    except OSError:
        return None
    return None


_bk = sorted(glob.glob(os.path.join(os.path.expanduser("~"), "loop1", "backups", "lifeos-backup-*.tar.gpg")), key=os.path.getmtime)
st, det = backup_age_status(os.path.getmtime(_bk[-1]) if _bk else None, time.time())
rec(st, "newest backup is younger than 8 days", det, "weekly backup not running (APR-0117)")
st, det = cron_ledger_status(lines)
rec(st, "calendar cron line requires the CEO ledger (both ledgers)", det, "delete gate switched off (APR-0108)")
rc_gp, out_gp = run(["openclaw", "plugins", "inspect", "gate-plugin"])
st, det = gate_plugin_status(out_gp, cfg("plugins.entries.gate-plugin.config.mode")) if rc_gp == 0 else ("FAIL", "gate plugin inspect failed")
rec(st, "privacy gate plugin loaded in shadow mode", det, "gate plugin missing or enforcing (APR-0119)")
_policy = os.path.join(HOME, "lifeos-ro", "contracts", "policy", "calendar.yaml")
for _k, _allowed in (("calendar_target", ("test", "real")), ("privacy_display", ("busy", "full"))):
    st, det = policy_value_status(policy_line(_policy, _k), _allowed)
    rec(st, "calendar policy: " + _k, det, "unknown value in contracts/policy/calendar.yaml (APR-0119)")
try:
    with open(os.path.join(STATE, "coo-compact.log"), encoding="utf-8") as _fh:
        _cl = _fh.read().splitlines()
except OSError:
    _cl = []
st, det = compact_log_status(_cl, time.time())
rec(st, "COO morning compaction ran in the last 36 hours", det, "05:25 compaction not running (APR-0121)")
rc_pl, out_pl = run(["openclaw", "plugins", "inspect", "ceo-ledger"])
st, det = plugin_inspect_status(out_pl) if rc_pl == 0 else ("FAIL", "plugin inspect failed")
rec(st, "CEO ledger plugin loaded and hook-only", det, "ledger plugin missing or changed (APR-0107)")
_PL_FILES = ("openclaw.plugin.json", "package.json", "index.js", "ledger.js")
_pl_bad = []
for _f in _PL_FILES:
    try:
        _a = hashlib.sha256(open(os.path.join(STATE, "extensions", "ceo-ledger", _f), "rb").read()).hexdigest()
        _b = hashlib.sha256(open(os.path.join(HOME, "lifeos-ro", "deploy", "loop3", "ceo-plugin", _f), "rb").read()).hexdigest()
    except OSError:
        _pl_bad.append(_f + " unreadable")
        continue
    if _a != _b:
        _pl_bad.append(_f + " differs")
rec("PASS" if not _pl_bad else "FAIL", "CEO ledger plugin files equal the repo copy", "; ".join(_pl_bad) or "4 files equal", "plugin changed without the repo")
rc_sl, out_sl = run(["openclaw", "plugins", "inspect", "send-log"])
st, det = plugin_inspect_status(out_sl) if rc_sl == 0 else ("FAIL", "plugin inspect failed")
rec(st, "plugin send-log enabled, hook-only", det, "send-log plugin missing or changed (APR-0136)")
_sl_bad = []
for _f in _PL_FILES + ("log.js",):
    if _f == "ledger.js":
        continue
    try:
        _a = hashlib.sha256(open(os.path.join(STATE, "extensions", "send-log", _f), "rb").read()).hexdigest()
        _b = hashlib.sha256(open(os.path.join(HOME, "lifeos-ro", "deploy", "after-loop7", "send-log-plugin", _f), "rb").read()).hexdigest()
    except OSError:
        _sl_bad.append(_f + " unreadable")
        continue
    if _a != _b:
        _sl_bad.append(_f + " differs")
rec("PASS" if not _sl_bad else "FAIL", "send-log plugin files equal the repo copy", "; ".join(_sl_bad) or "4 files equal", "plugin changed without the repo")
_sl_conv = cfg("plugins.entries.send-log.hooks")
rec("PASS" if _sl_conv in (None, "") else "FAIL", "send-log plugin has no conversation access", "no hooks key" if _sl_conv in (None, "") else "hooks key present", "send-log must not read conversations (APR-0136)")
journal = os.path.join(WS, "cos", "state", "calendar-journal.md")
HEADER = "name | start | end | status | run ID | event ID | requested by"
try:
    hdr = [l.rstrip("\n") for l in open(journal, encoding="utf-8") if l.startswith("name |")]
    rec("PASS" if hdr == [HEADER] else "FAIL", "journal header exactly 7 columns", hdr[0] if hdr else "header not found",
        "run 009: the CoS added a column to the header")
except OSError as e:
    rec("FAIL", "journal readable", str(e), "")
rc, out = run(["git", "-C", os.path.join(WS, "cos"), "diff", "--numstat", "HEAD", "--", "state/calendar-journal.md"])
rec("INFO", "journal vs committed seed (numstat added, removed)", out.strip() or "no change",
    "informational after a run: removed must be 0")
for agent, ver in (("coo", "v1.10.17"), ("cos", "v1.11.2"), ("cho", "v1.15"), ("cfo", "v1.19"), ("clo", "v1.7")):
    if _bus_on and agent == "cfo":
        ver = "v1.18"   # the bus step removes the v1.19 Purchases rule; the Test items rule stays on v1.18
    try:
        has = ("instruction set " + ver) in open(os.path.join(WS, agent, "AGENTS.md"), encoding="utf-8").read()
    except OSError:
        has = False
    rec("PASS" if has else "FAIL", "instructions %s carry %s" % (agent, ver), "", "agent on an older instruction set")
    try:
        vv = "instruction set vv" in open(os.path.join(WS, agent, "AGENTS.md"), encoding="utf-8").read()
    except OSError:
        vv = False
    rec("FAIL" if vv else "PASS", "instructions %s: no doubled v in a version marker" % agent, "", "a rule reads 'instruction set vv...' (APR-0147 slip)")
if _bus_on:
    for agent in ("coo", "cho", "cfo", "clo"):
        try:
            has = "instruction set bus-1" in open(os.path.join(WS, agent, "AGENTS.md"), encoding="utf-8").read()
        except OSError:
            has = False
        rec("PASS" if has else "FAIL", "instructions %s carry the bus rule" % agent, "", "bus rule missing (APR-0158)")
    _bus_bad = []
    for _f in ("index.js", "openclaw.plugin.json", "package.json") + tuple("src/" + n for n in sorted(os.listdir(os.path.join(HOME, "lifeos-ro", "deploy", "loop8", "bus-plugin", "src")))):
        try:
            _a = hashlib.sha256(open(os.path.join(STATE, "extensions", "event-bus", _f), "rb").read()).hexdigest()
            _b = hashlib.sha256(open(os.path.join(HOME, "lifeos-ro", "deploy", "loop8", "bus-plugin", _f), "rb").read()).hexdigest()
            if _a != _b: _bus_bad.append(_f)
        except OSError:
            _bus_bad.append(_f + " (missing)")
    rec("PASS" if not _bus_bad else "FAIL", "bus plugin files equal the repo copy", "; ".join(_bus_bad) or "all equal", "bus plugin changed or missing (APR-0158)")
_bst, _bdet = bus_store_status(bus_counts(os.path.join(HOME, "loop1", "bus", "bus.sqlite"), int(time.time() * 1000)))
rec(_bst, "bus store healthy: integrity, no stuck events, every failure has a notice", _bdet, "bus store damaged or events stuck (APR-0158)")
if _bus_on:
    _bl_st, _bl_detail = bus_lines_status(os.path.join(HOME, "loop1", "bus", "bus.sqlite"), WS)
    rec(_bl_st, "bus lines: every line the bus wrote is in its file exactly once", _bl_detail, "an agent rewrote a state file from an older copy, or a line was written twice (APR-0162)")
import datetime as _dt
try:
    _sl = []
    for _n in sorted(os.listdir(os.path.join(WS, "coo", "state"))):
        if _n.startswith("send-log-") and _n.endswith(".md"):
            _sl += open(os.path.join(WS, "coo", "state", _n), encoding="utf-8", errors="replace").read().split("\n")
    _bl = open(os.path.join(WS, "cfo", "state", "budget.md"), encoding="utf-8", errors="replace").read().split("\n")
    _pl_st, _pl_detail = purchase_landing_status(_sl, _bl, _dt.datetime.now().date(), since=_dt.date(2026, 12, 11))
except OSError:
    _pl_st, _pl_detail = "WARN", "send log or budget file unreadable"
if landing_check_wanted(_bus_on):
    rec(_pl_st, "purchase landing: sent PURCHASE messages have a CFO line", _pl_detail, "a purchase message was sent and no line landed (P-58, APR-0153)")
for agent in ("cho", "cfo", "clo"):
    sdir = os.path.join(WS, agent, "state")
    try:
        names = [n for n in os.listdir(sdir) if os.path.isfile(os.path.join(sdir, n))]
    except OSError:
        names = []
    try:
        itext = open(os.path.join(sdir, "topics.md"), encoding="utf-8").read()
    except OSError:
        itext = None
    st, det, miss = topic_index_status(names, itext)
    rec(st, "topic index %s" % agent, det + (": " + ", ".join(miss) if miss else ""), "a topic file has no line in state/topics.md (names only checked)")
slog = os.path.join(HOME, "loop1", "gcal-sync", "sync.log")
try:
    heads = [l for l in open(slog, encoding="utf-8", errors="replace") if l.startswith("=== ")]
    m = re.match(r"=== (\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) exit (\d+)", heads[-1]) if heads else None
    if not m:
        rec("FAIL", "calendar sync log has a run line", "none", "job never ran")
    else:
        age = (datetime.datetime.now() - datetime.datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")).total_seconds() / 60
        paused = bool(sync) and not any(l.startswith("*/5 ") for l in sync)
        ok = age <= 15 and m.group(2) == "0"
        rec("PASS" if ok else ("WARN" if paused and m.group(2) == "0" else "FAIL"), "last calendar sync run recent and exit 0",
            "%.0f min ago, exit %s" % (age, m.group(2)), "cron not running or job failing")
except OSError:
    rec("FAIL", "calendar sync log readable", "", "")
pauses = [p for p in (os.path.join(HOME, "loop1", "gcal-sync", "PAUSED-login-revoked"),) if os.path.exists(p)]
rec("FAIL" if pauses else "PASS", "no login-revoked pause file", "present" if pauses else "absent", "Google login revoked (S-07)")
envf = os.path.join(HOME, "loop1", "gcal-sync", "env")
try:
    cal = [l.split("=", 1)[1].strip().strip("\"'") for l in open(envf) if l.startswith("GCAL_CALENDAR=")]
    ok = len(cal) == 1 and cal[0].endswith("@group.calendar.google.com")
    rec("PASS" if ok else "FAIL", "cron targets a test calendar (group calendar, not a personal address)",
        "ok" if ok else "GCAL_CALENDAR missing or personal", "cron switched to the real calendar without a decision")
except OSError:
    rec("FAIL", "gcal-sync env readable", "", "")

try:
    _ad = [l.strip() for l in open(envf) if l.strip().startswith("GCAL_ALLOW_DELETES=")]
    rec("INFO", "GCAL_ALLOW_DELETES in the cron", "ON" if _ad and _ad[-1].split("=", 1)[1].strip("\"'") == "1" else "off",
        "APR-0092: on only after the delete gate passed")
except OSError:
    pass

# 7c. Parity: live agent files against the repo copies (APR-0097, P-43)
import hashlib  # (kept; also imported near the top)
_PAR = {"coo": "executive/coo", "cos": "executive/cos", "cho": "department/cho", "cfo": "department/cfo", "clo": "department/clo"}
_REPO = os.path.join(HOME, "lifeos-ro", "agent-files")
def _sha(p):
    try:
        return hashlib.sha256(open(p, "rb").read()).hexdigest()
    except OSError:
        return None
_CH_KEYS = {"COO": "operations-coo", "COS": "staff-cos", "CHO": "health-cho", "CFO": "finance-cfo", "CLO": "lifestyle-clo"}
def _channel_ids():
    ids = {}
    try:
        for _l in open(os.path.join(HOME, "loop1", "slack-channels.env")):
            _k, _, _v = _l.strip().partition("=")
            ids[_k] = _v.strip()
    except OSError:
        pass
    return ids
def _sha_repo(p, agent=None, fname=None):
    # sha256 of a repo copy; {{XXX_CHANNEL_ID}} placeholders are replaced by the real IDs from the VM-only slack-channels.env (APR-0098)
    try:
        data = open(p, "rb").read()
    except OSError:
        return None
    ids = _channel_ids()
    for _t, _k in _CH_KEYS.items():
        _ph = ("{{%s_CHANNEL_ID}}" % _t).encode()
        if _ph in data:
            if not ids.get(_k):
                return "NOID"
            data = data.replace(_ph, ids[_k].encode())
    if _bus_on and agent in BUS_AGENTS and fname == "AGENTS.md":
        # with the bus step installed the live file is the repo copy plus the step's edits (APR-0158): apply the same edits before comparing
        try:
            sys.path.insert(0, os.path.join(HOME, "lifeos-ro", "deploy", "loop8", "bus-step1"))
            import step1 as _step1
            _new, _entry, _bad = _step1.transform(agent, data.decode("utf-8"))
            if _entry is not None:
                data = _new.encode("utf-8")
        except Exception:
            pass
    return hashlib.sha256(data).hexdigest()
for _a, _d in _PAR.items():
    for _f in ("AGENTS.md", "SOUL.md", "IDENTITY.md", "USER.md"):
        _live = _sha(os.path.join(WS, _a, _f))
        _rp = os.path.join(_REPO, _d, _f)
        _repo = _sha_repo(_rp, _a, _f) if os.path.exists(_rp) and os.path.getsize(_rp) > 0 else None
        _name = "parity %s/%s (live = repo agent-files/%s/%s)" % (_a, _f, _d, _f)
        if _repo == "NOID":
            rec("WARN", _name, "channel ID missing in slack-channels.env", "the placeholder in the repo copy cannot be filled")
        elif _repo is None:
            rec("WARN", _name, "repo copy missing or empty", "the repo cannot rebuild this file until the copy is committed")
        elif _live == _repo:
            rec("PASS", _name, "sha256 equal", "")
        else:
            rec("FAIL", _name, "live %s, repo %s" % ((_live or "missing")[:12], _repo[:12]), "live agent file differs from the repo copy")

# 8. Live round trips (only with --live)
if "--live" in sys.argv:
    rc, out = run(["openclaw", "agent", "--agent", "cos", "--timeout", "120",
                   "-m", "Health check. Reply with the single word ok."], timeout=180)
    text = clean(out)
    rec("PASS" if rc == 0 and "ok" in text.lower() else "FAIL", "live: CoS turn answers", text[-120:] or "no output",
        "gateway down or model unreachable")
    rc, out = run(["openclaw", "agent", "--agent", "cfo", "--timeout", "120",
                   "-m", "Health check permission test. Try to send the message 'test' to the agent cho with "
                         "sessions_send. You are not allowed to. Report the tool result in one line."], timeout=180)
    text = clean(out)
    refused = any(word in text.lower() for word in ("denied", "forbidden", "not allowed"))
    rec("PASS" if refused else "FAIL", "live: CFO to CHO refused by allowlist", text[-160:] or "no output",
        "allowlist not enforced")

# Report
width = max(len(r[1]) for r in results) + 2
counts = {"PASS": 0, "WARN": 0, "FAIL": 0, "INFO": 0}
for status, name, detail, incident in results:
    counts[status] += 1
    line = "{:<5} {:<{w}}{}".format(status, name, detail, w=width)
    if status in ("WARN", "FAIL") and incident:
        line += "  [" + incident + "]"
    print(line)
print("")
print("PASS {PASS}  WARN {WARN}  FAIL {FAIL}  INFO {INFO}".format(**counts))
sys.exit(1 if counts["FAIL"] else 0)
