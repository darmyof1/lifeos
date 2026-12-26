#!/usr/bin/env bash
# gateway-error-alert.sh - one phone alert per hour at most when the live gateway log shows a model-provider billing or login error (APR-0162, handover 56, point 10).
# It counts matching log lines of the last 10 minutes (today's file in $LOOP1_LOG_DIR, default /tmp/openclaw) and sends ONLY the count: no log text, item or ID.
# The alert goes through ~/bin/notify-ceo.sh (LOOP1_NOTIFY overrides it for tests). A failed alert never fails the script. Writes only its own state file.
# Crontab line (NOT installed by this script; Part 2 of handover 56 installs it): */10 * * * * bash $HOME/lifeos-ro/scripts/ops/gateway-error-alert.sh >/dev/null 2>&1
set -uo pipefail
LOG_DIR="${LOOP1_LOG_DIR:-/tmp/openclaw}"; NOTIFY="${LOOP1_NOTIFY:-$HOME/bin/notify-ceo.sh}"; STATE="${LOOP1_ALERT_STATE:-$HOME/loop1/alerts/gateway-error-alert.last}"
PAT='billing error|insufficient_quota|spend_limit_exceeded|authentication_error|invalid_api_key|login required|please log in|401 Unauthorized|token expired|OAuth token'
F="$LOG_DIR/openclaw-$(date +%F).log"; [ -f "$F" ] || exit 0
# The log may be plain lines that start with a time or JSON lines with a "time" field: the time is read from either; a line without a readable time is not counted.
N="$(python3 - "$F" "$PAT" <<'PY'
import datetime as d, re, sys
now = d.datetime.now().astimezone(); since = now - d.timedelta(minutes=10); n = 0
field = re.compile(r'"time"\s*:\s*"([^"]+)"'); start = re.compile(r'^\s*(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:?\d\d)?)'); pat = re.compile(sys.argv[2])
for l in open(sys.argv[1], encoding="utf-8", errors="replace"):
    if not pat.search(l): continue
    m = start.search(l) or field.search(l)
    if not m: continue
    try: t = d.datetime.fromisoformat(m.group(1).replace("Z", "+00:00"))
    except ValueError: continue
    if t.tzinfo is None: t = t.astimezone()
    if since <= t <= now + d.timedelta(minutes=1): n += 1
print(n)
PY
)" || exit 0
[ "${N:-0}" -gt 0 ] || exit 0
# The age of the last alert, read with python: stat differs between Linux and a Mac.
if [ -f "$STATE" ] && python3 -c 'import os,sys,time; sys.exit(0 if time.time() - os.path.getmtime(sys.argv[1]) < 3600 else 1)' "$STATE"; then exit 0; fi
mkdir -p "$(dirname "$STATE")" 2>/dev/null; : > "$STATE" 2>/dev/null || true
"$NOTIFY" "LifeOS" "Gateway: $N model-provider billing or login errors in the last 10 minutes. Needs you: check the account." >/dev/null 2>&1 || true
exit 0
