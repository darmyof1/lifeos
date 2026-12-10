#!/usr/bin/env python3
"""Push job for the CoS calendar journal (P-28, APR-0077). Code, not the model (ADR-0008, ADR-0011).

Reads the journal (the CoS keeps it at state/calendar-journal.md), pushes entries to Google Calendar and
appends the result as NEW lines. It never edits or removes a line (APR-0054, APR-0057, APR-0058).

Journal line:  name | start | end | status | run ID | event ID | requested by [| detail]
Lines the job writes use "sync" as requested by, and a detail:  google=<id>   attempt=2; error=...   reason=...

What it does, per entry (the latest line of each name decides):
  written           push it: create the event, or move the old event when a "moved" line with the same run ID and
                    event ID came first (APR-0057), then append  pushed  with the Google event ID
  failed            retry on the next run until 5 attempts; the 5th failure is final and the alert goes to the COO channel
  deleted           only with --allow-deletes, only after a  delete-pending-approval  line for the same event ID (APR-0044);
                    with --require-ceo-ledger PATH (once per ledger file) also only if a ledger holds a CEO entry for it (APR-0100, APR-0102)
  requested, pushed, conflict, moved, delete-pending-approval   nothing to do
Before it creates anything it searches Google for the exact title (APR-0034). A write that worked but looked failed is
therefore not repeated. If the title exists at another time, or twice, the job appends  conflict  and touches nothing.

If Google says the login was revoked (invalid_grant, HTTP 401) all writes pause: a pause file is written, one alert is
sent, and later runs do nothing until the CEO has logged in again and removed the file (S-07, APR-0043).

Only title, start and end go to Google (APR-0032), plus the free or busy flag and all-day dates (APR-0146, P-56): every entry
is pushed transparent (free) unless its detail carries block=busy (opaque, busy); an entry with start and end both at 00:00,
one day or more apart, is pushed as an all-day event (date fields, end day not included); only that form may span more
than one day. A move that changes blocking status also updates the Google event's flag; events that already exist keep
their flag otherwise. The dry run prints the flag and the dates for each entry (no title for privacy entries).
Personal events are never touched: the scripts in gcal_common only move or delete mandated, single events.

Usage (run with the gcalcli Python, which has the Google libraries; see guides/calendar-sync-job.md):
  gcal_sync.py [--calendar <calendar-id>] [--dry-run] [--allow-deletes] [--journal PATH] [--state-dir DIR]
               [--policy PATH] [--privacy-display busy|full]
Calendar (APR-0119): --calendar wins; else calendar_target in the policy file picks the setting: test -> GCAL_CALENDAR,
real -> GCAL_CALENDAR_REAL (unset: the job refuses before any Google call). Display of privacy=high entries: privacy_display
in the policy file (busy default, or full: real title plus the hidden key); a change is applied to events already in Google.
  gcal_sync.py --test-alert          send one test message to the alert channel and stop
Alert target (never committed): LIFEOS_ALERT_TARGET (for example channel:C0123456789) and LIFEOS_ALERT_ACCOUNT (default: default).
Exit codes: 0 done, 2 usage, 3 paused (login revoked), 4 could not start (login file, libraries, journal).
"""
import argparse
import datetime
import json
import os
import subprocess
import sys

try:
    import fcntl
except ImportError:  # not on Linux or macOS; the lock is skipped
    fcntl = None

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gcal_busy as gb  # noqa: E402
import gcal_common as gc  # noqa: E402

MAX_ATTEMPTS = 5
MAX_PER_RUN = 20
STATUSES = ("requested", "written", "pushed", "failed", "conflict", "moved", "delete-pending-approval", "deleted")
SYNC_BY = "sync"
DEFAULT_JOURNAL = "~/loop1/workspaces/cos/state/calendar-journal.md"
DEFAULT_STATE_DIR = "~/loop1/gcal-sync"
PAUSE_FILE = "PAUSED-login-revoked"
DEFAULT_POLICY = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "contracts", "policy", "calendar.yaml")
DISPLAY_MODES = ("busy", "full")
TARGETS = ("test", "real")
MAX_RECONCILE = 50              # events checked per run for a display-mode change (one Google read each)


def policy_value(path, key):
    """The value of a top-level  key: value  line of the policy file (comments and quotes stripped), or None when the file
    or the key is missing. A tiny reader on purpose: the sync Python has no YAML library."""
    try:
        with open(os.path.expanduser(path), encoding="utf-8") as fh:
            for raw in fh:
                if raw.startswith(key + ":"):
                    v = raw.split(":", 1)[1].split("#", 1)[0].strip().strip("\"'").strip()
                    return v
    except (OSError, UnicodeDecodeError):
        return None
    return None


def display_mode(policy, override=None, alert=None):
    """APR-0119: busy or full. The command-line value wins; else the policy line. Missing, unknown or unreadable: busy, one alert."""
    value = override if override is not None else policy_value(policy, "privacy_display")
    if value in DISPLAY_MODES:
        return value
    if alert is not None:
        alert("privacy_display unreadable, using busy")
    return "busy"


def calendar_target(policy):
    """APR-0119: test (default, also when the key or file is missing) or real. Any other value is returned as is, so the caller refuses."""
    value = policy_value(policy, "calendar_target")
    return "test" if value is None or value == "" else value


def resolve_calendar(policy, env, explicit=None):
    """(calendar id, error text). --calendar wins. Target test uses GCAL_CALENDAR; real uses GCAL_CALENDAR_REAL, and with no value
    there the job refuses before any Google call. An unknown target refuses too."""
    if explicit:
        return explicit, ""
    target = calendar_target(policy)
    if target == "test":
        cal = env.get("GCAL_CALENDAR", "")
        return (cal, "") if cal else ("", "--calendar is required (or set GCAL_CALENDAR; calendar_target is test)")
    if target == "real":
        cal = env.get("GCAL_CALENDAR_REAL", "")
        return (cal, "") if cal else ("", "calendar_target is real but GCAL_CALENDAR_REAL is not set; the real calendar is not set up. Nothing was read or written")
    return "", "calendar_target has an unknown value; use test or real. Nothing done"


class Entry:
    __slots__ = ("lineno", "name", "start", "end", "status", "run", "event", "by", "detail")

    def __init__(self, lineno, name, start, end, status, run, event, by, detail=""):
        self.lineno, self.name, self.start, self.end, self.status = lineno, name, start, end, status
        self.run, self.event, self.by, self.detail = run, event, by, detail


# ---------------------------------------------------------------- the journal

def parse_journal(text):
    """Entries in file order. Header lines, notes and lines with an unknown status are skipped."""
    entries = []
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 7 or gc.TITLE_RE.match(parts[0]) is None or parts[3] not in STATUSES:
            continue
        detail = " | ".join(parts[7:]) if len(parts) > 7 else ""
        entries.append(Entry(n, parts[0], parts[1], parts[2], parts[3], parts[4], parts[5], parts[6], detail))
    return entries


def clean(text, limit=120):
    """One short line that cannot break the table."""
    text = " ".join(str(text).replace("|", "/").split())
    return text if len(text) <= limit else text[:limit - 3] + "..."


def format_line(e, status, detail):
    return " | ".join([e.name, e.start, e.end, status, e.run, e.event, SYNC_BY, clean(detail, 200)])


def append_line(journal, line):
    """Append one line to the journal. The file may lack a final newline."""
    path = os.path.expanduser(journal)
    prefix = ""
    try:
        with open(path, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            if fh.tell() > 0:
                fh.seek(-1, os.SEEK_END)
                if fh.read(1) != b"\n":
                    prefix = "\n"
    except FileNotFoundError:
        pass
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    try:
        os.write(fd, (prefix + line + "\n").encode("utf-8"))
    finally:
        os.close(fd)


def latest_by_name(entries):
    """The latest entry of each name, in the order of their last line, and the failed-attempt count of each."""
    latest, attempts = {}, {}
    for e in entries:
        latest[e.name] = e
        attempts[e.name] = attempts.get(e.name, 0) + 1 if e.status == "failed" else 0
    return sorted(latest.values(), key=lambda e: e.lineno), attempts


def moved_hint(entries, e):
    """The moved line written just before this entry with the same run ID and event ID (APR-0057)."""
    hint = None
    if e.run and e.event:
        for x in entries:
            if x.lineno >= e.lineno:
                break
            if x.status == "moved" and x.run == e.run and x.event == e.event:
                hint = x
    return hint


def delete_was_requested(entries, e):
    return any(x.lineno < e.lineno and x.status == "delete-pending-approval" and x.event == e.event for x in entries)


LEDGER_GRACE_SECONDS = 300      # an approval may arrive this long before the job first saw the pending line (cron interval)
LEDGER_MAX_AGE_SECONDS = 48 * 3600


def _utc(text):
    t = datetime.datetime.fromisoformat(str(text).replace("Z", "+00:00"))
    return t if t.tzinfo else t.replace(tzinfo=datetime.timezone.utc)


def _state_json(state_dir, name):
    try:
        with open(os.path.join(state_dir, name), encoding="utf-8") as fh:
            d = json.load(fh)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def _save_state_json(state_dir, name, data):
    os.makedirs(state_dir, exist_ok=True)
    tmp = os.path.join(state_dir, name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(data, fh, sort_keys=True)
    os.replace(tmp, os.path.join(state_dir, name))


def pending_key(e):
    return e.run + "|" + e.event


def note_pending_seen(state_dir, entries, now=None):
    """APR-0102: the journal has no time column, so the job remembers when it first saw each delete-pending-approval line
    (state file ceo-ledger-seen.json). A Slack approval older than that moment (less the grace) does not count."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    seen = _state_json(state_dir, "ceo-ledger-seen.json")
    new = {pending_key(x): now.strftime("%Y-%m-%dT%H:%M:%SZ") for x in entries
           if x.status == "delete-pending-approval" and pending_key(x) not in seen}
    if new:
        seen.update(new)
        _save_state_json(state_dir, "ceo-ledger-seen.json", seen)


def _closed_state(state_dir):
    return _state_json(state_dir, "ceo-ledger-closed.json") if state_dir else {}


def mark_event_closed(state_dir, event, now=None):
    """APR-0110: remember when a delete for this event ID ran, so a plain approval can be checked against what was waiting at the time."""
    closed = _state_json(state_dir, "ceo-ledger-closed.json")
    closed[event.lower()] = (now or datetime.datetime.now(datetime.timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    _save_state_json(state_dir, "ceo-ledger-closed.json", closed)


def plain_approval_ambiguous(entries, e, t, seen, closed):
    """APR-0110: True if, at the time t of a plain approval (no event ID in the message), any OTHER event could have been waiting
    for approval. Fail closed: a pending line the job has no first-seen time for counts as waiting. A pending line counts as waiting
    at t if the job first saw it (less the grace) not later than t and not more than 48 h before t, and it was not closed (a later
    pushed line for the same event ID) before t. An event closed before this rule existed has no closed time and counts as closed."""
    for x in entries:
        if x.status != "delete-pending-approval" or x.event.lower() == e.event.lower():
            continue
        try:
            fs = _utc(seen[pending_key(x)])
        except (KeyError, ValueError, TypeError):
            return True
        if fs - datetime.timedelta(seconds=LEDGER_GRACE_SECONDS) > t or (t - fs).total_seconds() > LEDGER_MAX_AGE_SECONDS:
            continue
        if any(y.lineno > x.lineno and y.status == "pushed" and y.event.lower() == x.event.lower() for y in entries):
            try:
                if _utc(closed[x.event.lower()]) <= t:
                    continue
            except (KeyError, ValueError, TypeError):
                continue
        return True
    return False


def find_ceo_approval(ledger, e, now=None, state_dir=None, entries=None):
    """APR-0100/0102/0110: the ledger entry (a dict) that approves this deleted line, or None. The ledger lives outside every agent
    workspace; one JSON object per line. Two kinds of entry, both need sender "CEO" and a time not later than now:
      scenario entry (runner, APR-0101):  run and event equal the deleted line's run and event.
      Slack entry (plugin, APR-0102/0103): approve_word is true (a missing field is false); the event ID is one of event_tokens
                                          (or, APR-0110, event_tokens is empty and no other event was waiting at the time of the
                                          message: see plain_approval_ambiguous; needs entries); the entry is not older than
                                          LEDGER_MAX_AGE_SECONDS; it is not older than the first time the job saw the pending line
                                          (less LEDGER_GRACE_SECONDS); its message_id was not used for an earlier delete.
    A missing or unreadable ledger, a damaged line, or a Slack entry with no state_dir approves nothing."""
    now = now or datetime.datetime.now(datetime.timezone.utc)
    try:
        with open(os.path.expanduser(ledger), encoding="utf-8") as fh:
            lines = fh.read().splitlines()
    except OSError:
        return None
    seen = _state_json(state_dir, "ceo-ledger-seen.json") if state_dir else {}
    used = set(_state_json(state_dir, "ceo-ledger-used.json")) if state_dir else set()
    closed = _closed_state(state_dir)
    first_seen = None
    if seen.get(pending_key(e)):
        try:
            first_seen = _utc(seen[pending_key(e)])
        except ValueError:
            first_seen = None
    for line in lines:
        try:
            r = json.loads(line)
            t = _utc(r["time"])
        except (ValueError, KeyError, TypeError):
            continue
        if not isinstance(r, dict) or r.get("sender") != "CEO" or t > now:
            continue
        if "event_tokens" not in r:
            if r.get("run") == e.run and r.get("event") == e.event:
                return r
            continue
        tokens = r.get("event_tokens")
        mid = str(r.get("message_id") or "")
        if not (r.get("approve_word") is True and isinstance(tokens, list)
                and mid and mid not in used
                and first_seen is not None and state_dir
                and t >= first_seen - datetime.timedelta(seconds=LEDGER_GRACE_SECONDS)
                and (now - t).total_seconds() <= LEDGER_MAX_AGE_SECONDS):
            continue
        if e.event.lower() in [str(x).lower() for x in tokens]:
            return r
        if not tokens and entries is not None and not plain_approval_ambiguous(entries, e, t, seen, closed):
            return r
    return None


def ceo_approval_recorded(ledger, e, now=None, state_dir=None, entries=None):
    return find_ceo_approval(ledger, e, now, state_dir, entries) is not None


def approved_by_any(ledgers, e, now=None, state_dir=None, entries=None):
    for ledger in ([ledgers] if isinstance(ledgers, str) else ledgers or []):
        r = find_ceo_approval(ledger, e, now, state_dir, entries)
        if r is not None:
            return r
    return None


def mark_ledger_used(state_dir, record):
    """A Slack approval covers one delete once: remember its message_id after the delete ran."""
    mid = str((record or {}).get("message_id") or "")
    if mid:
        used = _state_json(state_dir, "ceo-ledger-used.json")
        used[mid] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        _save_state_json(state_dir, "ceo-ledger-used.json", used)


def detail_value(detail, field):
    """Value of  field=value  in a detail column such as  google=abc; privacy=high ."""
    for part in (detail or "").split(";"):
        k, _, v = part.strip().partition("=")
        if k == field:
            return v.strip()
    return ""


def is_high_privacy(entries, name):
    """A high-privacy entry shows in Google as busy (APR-0032). The CoS marks it with privacy=high in the detail column."""
    return any(x.name == name and detail_value(x.detail, "privacy") == "high" for x in entries)


def high_for_entry(entries, e):
    """High privacy for this entry: marked on its name, or inherited through a move from a high-privacy old name,
    so a forgotten marker on the new line can never put a mandated title into Google."""
    if is_high_privacy(entries, e.name):
        return True
    hint = moved_hint(entries, e)
    return hint is not None and is_high_privacy(entries, hint.name)


def last_pushed(entries, name, before=None):
    """The latest pushed line of this name that has a Google event ID."""
    found = None
    for x in entries:
        if before is not None and x.lineno >= before:
            break
        if x.name == name and x.status == "pushed" and detail_value(x.detail, "google"):
            found = x
    return found


# ---------------------------------------------------------------- the push of one entry

class Conflict(Exception):
    pass


class TokenRevoked(Exception):
    pass


def is_token_revoked(exc):
    text = str(exc).lower()
    return "invalid_grant" in text or gc.http_status(exc) == 401


def entry_times(e, tz):
    """Start, end and length in minutes of an entry, or raise Conflict when the entry cannot be pushed as written."""
    try:
        gc.validate_title(e.name)
        start = gc.parse_local(e.start.replace(" ", "T"), tz)
        end = gc.parse_local(e.end.replace(" ", "T"), tz)
    except gc.CalendarError as exc:
        raise Conflict(str(exc)[:160])
    minutes = int((end - start).total_seconds() // 60)
    midnight = datetime.time(0, 0)
    whole_days = start.time() == midnight and end.time() == midnight and end > start
    if minutes < 1 or (minutes > 1440 and not whole_days):  # only a 00:00 to 00:00 entry may span more than one day (APR-0146)
        raise Conflict("the end must be after the start, within one day")
    if start.date() != gc.title_date(e.name):
        raise Conflict("the date in the title is not the date of the start (APR-0035)")
    return start, end, minutes


def is_allday_entry(start, end):
    """Start and end both at 00:00 and one day or more apart: pushed as an all-day event, the end day exclusive (APR-0146)."""
    midnight = datetime.time(0, 0)
    return start.time() == midnight and end.time() == midnight and end.date() > start.date()


def block_flag(e):
    """The Google free or busy flag of an entry: opaque (busy) only when its detail carries block=busy, else transparent (APR-0146)."""
    return "opaque" if detail_value(e.detail, "block") == "busy" else "transparent"


def flag_before_move(entries, hint, e):
    """The flag the entry had before a move: the moved line's own detail, or the last written line of the old name before it."""
    if detail_value(hint.detail, "block") == "busy":
        return "opaque"
    old = [x for x in entries if x.name == hint.name and x.status == "written" and x.lineno < hint.lineno]
    return "opaque" if old and detail_value(old[-1].detail, "block") == "busy" else "transparent"


def flag_change(entries, hint, e):
    """The new flag when a move changes blocking status, else None (existing events keep their flag, APR-0146)."""
    if hint is None:
        return None
    new = block_flag(e)
    return new if flag_before_move(entries, hint, e) != new else None


def describe_send(e, entries, tz, mode="busy"):
    """What the dry run says it would send for an entry: flag and dates, never the title of a privacy entry (APR-0146)."""
    start, end, minutes = entry_times(e, tz)
    flag = "busy" if block_flag(e) == "opaque" else "free"
    if is_allday_entry(start, end):
        return "flag=%s all-day start=%s end=%s (end day not included)" % (flag, start.date().isoformat(), end.date().isoformat())
    return "flag=%s timed start=%s end=%s" % (flag, start.replace(tzinfo=None).isoformat(timespec="minutes"),
                                                end.replace(tzinfo=None).isoformat(timespec="minutes"))


def same_times(event, start, end):
    try:
        if gc.is_allday(event):
            return (event["start"]["date"] == start.date().isoformat() and event["end"]["date"] == end.date().isoformat()
                    and is_allday_entry(start, end))
        return (gc.parse_google_time(event["start"]["dateTime"]) == start and
                gc.parse_google_time(event["end"]["dateTime"]) == end)
    except (KeyError, ValueError):
        return False


def push_busy_entry(service, calendar, e, hint, entries, tz, dry_run, mode="busy"):
    """A high-privacy entry: in busy mode Google gets the title busy and a hidden key, never the mandated title (APR-0079).
    In full mode (APR-0119) it gets the mandated title and the same hidden key."""
    start, end, minutes = entry_times(e, tz)
    if is_allday_entry(start, end):
        raise Conflict("a high-privacy entry cannot be a whole-day or multi-day entry yet")
    start_text = start.replace(tzinfo=None).isoformat(timespec="minutes")
    key = e.event
    flag = block_flag(e)
    change = flag_change(entries, hint, e)
    if not key:
        raise Conflict("a high-privacy entry needs an event ID")
    found = gb.find_keyed(service, calendar, key, start.date(), tz) if mode == "full" else gb.find_busy(service, calendar, key, start.date(), tz)
    if len(found) > 1:
        raise Conflict("more than one busy event in Google has this key")
    if len(found) == 1:
        if same_times(found[0], start, end):
            try:
                shown = gb.set_display(service, calendar, found[0]["id"], key, e.name, mode, dry_run)
                if change is not None and gb.set_transparency(service, calendar, found[0]["id"], key, change, dry_run) == "flag updated":
                    shown = "flag updated" if shown == "unchanged" else shown + ", flag updated"
            except gc.CalendarError as exc:
                raise Conflict(str(exc)[:160])
            return ("already in Google (%s)" % mode) if shown == "unchanged" else shown, found[0]["id"]
        raise Conflict("a busy event with this key exists in Google at another time")
    # The earlier Google event of this entry: through a move the old name, otherwise the same name marked high later.
    old = last_pushed(entries, hint.name if hint is not None else e.name, e.lineno)
    if old is not None:
        old_id = detail_value(old.detail, "google")
        try:
            event = gc.get_event(service, calendar, old_id)
        except gc.CalendarError:
            event = None
        if event is not None:
            if mode == "busy" and gb.is_busy_event(event):
                r = gb.move_busy(service, calendar, old_id, key, start_text, minutes, tz, dry_run, change)
                return "moved (busy)", r["id"]
            if gb.key_of(event):  # a keyed event (busy or full title): move it and set the title for the mode
                r = gb.move_keyed(service, calendar, old_id, key, e.name, mode, start_text, minutes, tz, dry_run, change)
                return "moved (%s)" % mode, r["id"]
            # Raising privacy: the normal event becomes a busy event (APR-0086), or in full mode keeps its title and gets the key.
            # A personal event is refused (conflict).
            if mode == "full":
                r = gb.mark_full(service, calendar, old_id, key, e.name, start_text, minutes, tz, dry_run, flag)
                return "marked (full)", r["id"]
            r = gb.make_busy(service, calendar, old_id, key, start_text, minutes, tz, dry_run, flag)
            return "made busy", r["id"]
    if mode == "full":
        r = gb.create_full(service, calendar, key, e.name, start.date(), start_text, minutes, tz, dry_run, flag)
        return "created (full)", r["id"]
    r = gb.create_busy(service, calendar, key, start.date(), start_text, minutes, tz, dry_run, flag)
    return "created (busy)", r["id"]


def push_entry(service, calendar, e, hint, tz, dry_run, entries=(), mode="busy"):
    """Make Google match this entry. Returns (action, google_id). Raises Conflict or any Google error."""
    if high_for_entry(entries, e):
        return push_busy_entry(service, calendar, e, hint, entries, tz, dry_run, mode)
    start, end, minutes = entry_times(e, tz)
    allday = is_allday_entry(start, end)
    start_text = start.replace(tzinfo=None).isoformat(timespec="minutes")
    flag = block_flag(e)
    change = flag_change(entries, hint, e)  # None unless this move changes blocking status; existing events keep their flag
    found = gc.find_events(service, calendar, e.name, tz)
    if len(found) > 1:
        raise Conflict("more than one event in Google has this exact title")
    if len(found) == 1:
        event = found[0]
        same = same_times(event, start, end)
        if same and change is None:
            return "already in Google", event["id"]
        if hint is not None and hint.name == e.name:
            r = gc.update_event(service, calendar, event["id"], start, end, allday, change, None, tz, dry_run)
            return ("flag updated" if same else "moved in place"), r["id"]
        raise Conflict("an event with this title exists in Google at another time")
    if hint is not None and hint.name != e.name:
        old = gc.find_events(service, calendar, hint.name, tz)
        if len(old) > 1:
            raise Conflict("more than one event in Google has the old title")
        if len(old) == 1:
            r = gc.update_event(service, calendar, old[0]["id"], start, end, allday, change, e.name, tz, dry_run)
            return "moved", r["id"]
    if allday:
        r = gc.create_allday_event(service, calendar, e.name, start.date(), end.date(), flag, tz, dry_run)
    else:
        r = gc.create_event(service, calendar, e.name, start_text, minutes, tz, dry_run, flag)
    return "created", r["id"]


def delete_entry(service, calendar, e, tz, dry_run, entries=()):
    note = "journal: deleted after delete-pending-approval, run " + e.run
    if is_high_privacy(entries, e.name):
        pushed = last_pushed(entries, e.name, e.lineno)
        if pushed is None:
            raise Conflict("no pushed line with a Google event ID for this high-privacy entry")
        try:
            r = gb.delete_busy(service, calendar, detail_value(pushed.detail, "google"), pushed.event,
                               approved=True, approval_note=note, dry_run=dry_run)
        except gc.CalendarError as exc:
            if str(exc) == "no event with that ID":
                return "already gone", ""
            raise
        return "deleted (busy)", r["id"]
    found = gc.find_events(service, calendar, e.name, tz)
    if len(found) > 1:
        raise Conflict("more than one event in Google has this exact title")
    if not found:
        return "already gone", ""
    r = gc.delete_event(service, calendar, found[0]["id"], e.name, approved=True, approval_note=note, dry_run=dry_run)
    return "deleted", r["id"]


# ---------------------------------------------------------------- alerts and pause

def now_text():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def make_alerter(state_dir, target, account, runner=subprocess.run):
    """alert(text) writes alerts.log and, when a target is set, posts to Slack with openclaw message send."""
    state = os.path.expanduser(state_dir)

    def alert(text):
        os.makedirs(state, exist_ok=True)
        text = clean(text, 400)
        result = "logged only (LIFEOS_ALERT_TARGET not set)"
        if target:
            cmd = ["openclaw", "message", "send", "--channel", "slack", "--account", account or "default",
                   "--target", target, "--message", text]
            try:
                r = runner(cmd, capture_output=True, text=True, timeout=60)
                result = "sent" if r.returncode == 0 else "send failed (exit %s): %s" % (r.returncode, clean(r.stderr or r.stdout, 160))
            except Exception as exc:
                result = "send failed (%s)" % type(exc).__name__
        with open(os.path.join(state, "alerts.log"), "a", encoding="utf-8") as fh:
            fh.write("%s | %s | %s\n" % (now_text(), result, text))
        return result

    return alert


def pause_path(state_dir):
    return os.path.join(os.path.expanduser(state_dir), PAUSE_FILE)


def write_pause(state_dir, reason):
    os.makedirs(os.path.expanduser(state_dir), exist_ok=True)
    with open(pause_path(state_dir), "w", encoding="utf-8") as fh:
        fh.write("%s | %s\n" % (now_text(), clean(reason, 200)))


class RunLock:
    """One run at a time. A second run exits quietly."""

    def __init__(self, state_dir):
        self.path = os.path.join(os.path.expanduser(state_dir), "run.lock")
        self.fh = None

    def __enter__(self):
        os.makedirs(os.path.dirname(self.path), exist_ok=True)
        self.fh = open(self.path, "a")
        if fcntl is not None:
            try:
                fcntl.flock(self.fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                self.fh.close()
                self.fh = None
        return self.fh is not None

    def __exit__(self, *exc):
        if self.fh is not None:
            self.fh.close()


# ---------------------------------------------------------------- display-mode reconcile (APR-0119)

def reconcile_display(service, calendar, entries, tz, dry_run, mode, out, counts):
    """When the display mode differs from what Google shows for a live privacy=high entry, fix it in the same run: busy to full sets
    the real title from the journal name, full to busy blanks it. Only events carrying the entry's hidden key; never recreated;
    no journal line (the journal keeps the real name in both modes). Newest entries first, MAX_RECONCILE reads per run.
    Raises on a revoked login so the caller pauses."""
    todo, _ = latest_by_name(entries)
    checked = 0
    for e in reversed(todo):
        if e.status != "pushed" or not is_high_privacy(entries, e.name) or not e.event:
            continue
        if "deleted" in e.detail or e.detail.strip() == "already gone":
            continue
        gid = detail_value(e.detail, "google")
        if not gid:
            continue
        if checked >= MAX_RECONCILE:
            out("stop   %d events checked for the display mode; the rest waits for the next run" % checked)
            break
        checked += 1
        try:
            shown = gb.set_display(service, calendar, gid, e.event, e.name, mode, dry_run)
        except gc.CalendarError:
            continue  # gone, or not carrying this key: not touched
        except Exception as exc:
            if is_token_revoked(exc):
                raise TokenRevoked(str(exc))
            out("failed %s: display mode check: %s" % (e.name, clean("%s: %s" % (type(exc).__name__, exc), 160)))
            continue
        if shown != "unchanged":
            counts["reconciled"] += 1
            out("%s %s: %s %s" % ("would" if dry_run else "done ", e.name, shown, gid))


# ---------------------------------------------------------------- one run

def pause_run(state_dir, alert, name, dry_run, out, exc, counts):
    out("error: the Google login was revoked or expired: %s" % clean(exc, 160))
    if not dry_run:
        write_pause(state_dir, "revoked while pushing " + name)
        alert("LifeOS calendar sync PAUSED: the Google login was revoked or expired. "
              "No calendar writes until the CEO logs in again (S-07). See guides/calendar-sync-job.md.")
    return 3, counts


def sync(service, calendar, journal, state_dir, alert, tz=gc.DEFAULT_TZ, dry_run=False, allow_deletes=False,
         max_per_run=MAX_PER_RUN, out=print, ceo_ledger=None, now=None, mode="busy"):
    """Process the journal once. Returns (exit code, counts). mode is the privacy display: busy or full (APR-0119)."""
    counts = {"pushed": 0, "conflict": 0, "failed": 0, "final": 0, "deleted": 0, "skipped": 0, "reconciled": 0}
    if os.path.exists(pause_path(state_dir)):
        out("paused: the Google login was revoked (%s). Log in again, then remove it." % pause_path(state_dir))
        return 3, counts
    path = os.path.expanduser(journal)
    try:
        with open(path, encoding="utf-8") as fh:
            entries = parse_journal(fh.read())
    except OSError as exc:
        out("error: cannot read the journal: %s" % exc)
        return 4, counts
    if ceo_ledger and not dry_run:
        note_pending_seen(state_dir, entries, now)
    todo, attempts = latest_by_name(entries)
    done = 0
    approvals = {}
    for e in todo:
        if e.status == "failed" and attempts[e.name] >= MAX_ATTEMPTS:
            continue
        if e.status not in ("written", "failed", "deleted"):
            continue
        if e.status == "deleted":
            if not allow_deletes:
                out("skip   %s: deleted in the journal, but --allow-deletes is not set (APR-0044)" % e.name)
                counts["skipped"] += 1
                continue
            if not delete_was_requested(entries, e):
                out("skip   %s: no delete-pending-approval line for event %s (APR-0044)" % (e.name, e.event))
                counts["skipped"] += 1
                continue
            if ceo_ledger:
                approvals[e.lineno] = approved_by_any(ceo_ledger, e, now, state_dir, entries)
                if approvals[e.lineno] is None:
                    out("skip   %s: no CEO approval record for event %s (APR-0100)" % (e.name, e.event))
                    counts["skipped"] += 1
                    continue
        if done >= max_per_run:
            out("stop   %d entries done this run; the rest waits for the next run" % done)
            break
        done += 1
        try:
            if e.status == "deleted":
                action, gid = delete_entry(service, calendar, e, tz, dry_run, entries)
                detail = ("google=%s; deleted" % gid) if gid else "already gone"
                counts["deleted"] += 1
                if not dry_run and approvals.get(e.lineno):
                    mark_ledger_used(state_dir, approvals[e.lineno])
                if not dry_run and ceo_ledger:
                    mark_event_closed(state_dir, e.event, now)
            else:
                action, gid = push_entry(service, calendar, e, moved_hint(entries, e), tz, dry_run, entries, mode)
                detail = "google=" + gid + ("; privacy=high" if high_for_entry(entries, e) else "")
                counts["pushed"] += 1
            label = ("privacy entry, event " + e.event) if (dry_run and high_for_entry(entries, e)) else e.name  # no title for privacy entries
            out("%s %s: %s %s" % ("would" if dry_run else "done ", label, action, gid))
            if dry_run and e.status != "deleted":
                out("       send: " + describe_send(e, entries, tz, mode))
            if not dry_run:
                append_line(journal, format_line(e, "pushed", detail))
        except (Conflict, gc.CalendarError) as exc:
            if is_token_revoked(exc):
                return pause_run(state_dir, alert, e.name, dry_run, out, exc, counts)
            counts["conflict"] += 1
            out("conflict %s: %s" % (e.name, exc))
            if not dry_run:
                append_line(journal, format_line(e, "conflict", "reason=" + str(exc)))
        except Exception as exc:
            if is_token_revoked(exc):
                return pause_run(state_dir, alert, e.name, dry_run, out, exc, counts)
            n = attempts.get(e.name, 0) + 1
            counts["failed"] += 1
            err = "%s: %s" % (type(exc).__name__, exc)
            out("failed %s: attempt %d of %d: %s" % (e.name, n, MAX_ATTEMPTS, clean(err, 160)))
            if not dry_run:
                detail = "attempt=%d; error=%s" % (n, clean(err, 100))
                if n >= MAX_ATTEMPTS:
                    detail += "; final"
                    counts["final"] += 1
                append_line(journal, format_line(e, "failed", detail))
                if n >= MAX_ATTEMPTS:
                    alert("LifeOS calendar sync: %s failed %d times and will not be retried (run %s, event %s). "
                          "CEO: please check." % (e.name, n, e.run, e.event))
    try:
        with open(path, encoding="utf-8") as fh:
            reconcile_display(service, calendar, parse_journal(fh.read()), tz, dry_run, mode, out, counts)
    except TokenRevoked as exc:
        return pause_run(state_dir, alert, "display mode check", dry_run, out, exc, counts)
    except OSError:
        pass
    return 0, counts


# ---------------------------------------------------------------- flag reconcile (APR-0149)

def written_entry_of(entries, e):
    """The entry the flag rule reads: the latest written line of this name (the CoS line holds block=busy; the push job's own
    pushed line does not), else the entry itself."""
    w = [x for x in entries if x.name == e.name and x.status == "written" and x.lineno < e.lineno]
    return w[-1] if w else e


def reconcile_flags(service, calendar, journal, tz=gc.DEFAULT_TZ, dry_run=True, out=print, include_titled=False):
    """APR-0149: make the free or busy flag of the events already in Google follow the rule a new entry gets (APR-0146).
    For every entry whose latest line is pushed and holds a Google event ID: wanted = block_flag(its written line).
    Only the flag is ever changed, never a title, time, description, place or date; nothing is created or deleted.
    An event is changed only through gb.set_transparency, which refuses an event without this entry's hidden key.
    include_titled (off by default, needs the CEO's word): an event without the key may be changed through the push job's own
    move path when its title is exactly the entry's, it is one LifeOS event and its times are the entry's.
    Returns (code, counts, changed): counts only, never a title, time or ID; the IDs of changed events are returned for the caller (kept on the VM only)."""
    counts = {"looked": 0, "right": 0, "to_free": 0, "to_busy": 0, "no_key": 0, "key_mismatch": 0, "refused_other": 0, "not_found": 0}
    changed = []
    try:
        with open(os.path.expanduser(journal), encoding="utf-8") as fh:
            entries = parse_journal(fh.read())
    except OSError as exc:
        out("error: cannot read the journal: %s" % exc)
        return 4, counts, changed
    latest, _ = latest_by_name(entries)
    for e in latest:
        gid = detail_value(e.detail, "google") if e.status == "pushed" else None
        if not gid:
            continue
        counts["looked"] += 1
        w = written_entry_of(entries, e)
        wanted = block_flag(w)
        try:
            event = gc.get_event(service, calendar, gid)
        except gc.CalendarError as exc:
            if "no event" in str(exc):
                counts["not_found"] += 1
            else:
                counts["refused_other"] += 1
            continue
        keyed = bool(gb.key_of(event))
        try:
            if keyed:
                if gb.key_of(event) != e.event:
                    counts["key_mismatch"] += 1
                    continue
                result = gb.set_transparency(service, calendar, gid, e.event, wanted, dry_run)
            elif include_titled:
                if event.get("summary") != e.name:
                    counts["refused_other"] += 1
                    continue
                start, end, _minutes = entry_times(w, tz)
                if not same_times(event, start, end):
                    counts["refused_other"] += 1
                    continue
                if gc.event_transparency(event) == wanted:
                    result = "unchanged"
                else:
                    gc.update_event(service, calendar, gid, start, end, is_allday_entry(start, end), wanted, None, tz, dry_run)
                    result = "flag updated"
            else:
                counts["no_key"] += 1
                continue
        except (Conflict, gc.CalendarError):
            counts["key_mismatch" if keyed else "refused_other"] += 1
            continue
        if result == "unchanged":
            counts["right"] += 1
            continue
        counts["to_free" if wanted == "transparent" else "to_busy"] += 1
        changed.append(gid)
        if not dry_run:
            detail = "google=" + gid + ("; privacy=high" if high_for_entry(entries, w) else "") + "; flag=" + ("free" if wanted == "transparent" else "busy")
            append_line(journal, format_line(w, "pushed", detail))
    return 0, counts, changed


def reconcile_summary(counts, dry_run):
    return ("reconcile flags (%s): looked at %d, already right %d, %s free %d, %s busy %d, refused %d (no key %d, key mismatch %d, other %d), not found %d" % (
        "dry run, nothing changed" if dry_run else "applied", counts["looked"], counts["right"],
        "would change to" if dry_run else "changed to", counts["to_free"], "would change to" if dry_run else "changed to", counts["to_busy"],
        counts["no_key"] + counts["key_mismatch"] + counts["refused_other"], counts["no_key"], counts["key_mismatch"], counts["refused_other"], counts["not_found"]))


# ---------------------------------------------------------------- command line

def main(argv=None, service=None, alert_runner=None):
    p = argparse.ArgumentParser(description="Push the CoS calendar journal to Google Calendar (P-28).")
    gc.add_common_args(p, write=True)
    p.add_argument("--journal", default=DEFAULT_JOURNAL, help="the CoS journal (default %s)" % DEFAULT_JOURNAL)
    p.add_argument("--state-dir", default=DEFAULT_STATE_DIR, help="lock, pause file and logs (default %s)" % DEFAULT_STATE_DIR)
    p.add_argument("--allow-deletes", action="store_true", help="also run approved deletes (APR-0044)")
    p.add_argument("--require-ceo-ledger", metavar="PATH", action="append", default=None,
                   help="run a delete only if a ledger (JSON lines, outside the agent workspaces) holds a CEO entry for it (APR-0100, APR-0102); "
                        "give the option once per ledger file (scenario ledger, Slack ledger)")
    p.add_argument("--max-per-run", type=int, default=MAX_PER_RUN)
    p.add_argument("--policy", default=DEFAULT_POLICY, help="the calendar policy file (default: contracts/policy/calendar.yaml of this repo copy)")
    p.add_argument("--privacy-display", choices=DISPLAY_MODES, default=None,
                   help="busy or full; overrides privacy_display in the policy file (tests)")
    p.add_argument("--test-alert", action="store_true", help="send one test message to the alert channel and stop")
    p.add_argument("--reconcile-flags", action="store_true",
                   help="APR-0149: make the free or busy flag of events already in Google follow the rule new entries get; "
                        "a dry run unless --apply; changes only the flag, only through the hidden key; prints counts only")
    p.add_argument("--apply", action="store_true", help="with --reconcile-flags: really change the flags (without it nothing is changed)")
    p.add_argument("--include-titled", action="store_true",
                   help="with --reconcile-flags: also events without the hidden key whose title and times are exactly the entry's (needs the CEO's word)")
    p.add_argument("--changed-ids-file", default=None, metavar="PATH",
                   help="with --reconcile-flags --apply: write the Google IDs of the changed events to this file (keep it on the VM only)")
    p.set_defaults(calendar=None)  # the calendar comes from --calendar or from calendar_target in the policy (APR-0119)
    args = p.parse_args(argv)

    alert = make_alerter(args.state_dir, os.environ.get("LIFEOS_ALERT_TARGET", ""),
                         os.environ.get("LIFEOS_ALERT_ACCOUNT", "default"), alert_runner or subprocess.run)
    if args.test_alert:
        print("alert: " + alert("LifeOS calendar sync: test alert. If you can read this, alerts reach this channel."))
        return 0
    calendar, problem = resolve_calendar(args.policy, os.environ, args.calendar)
    if problem:
        print("error: " + problem, file=sys.stderr)
        return 2 if problem.startswith("--calendar is required") else 4
    args.calendar = calendar
    if os.path.exists(pause_path(args.state_dir)):
        print("paused: the Google login was revoked (%s). Log in again, then remove it." % pause_path(args.state_dir))
        return 3
    with RunLock(args.state_dir) as got:
        if not got:
            print("another run is active; nothing to do")
            return 0
        try:
            if service is None:
                service = gc.build_service(args.token)
        except gc.CalendarError as exc:
            if is_token_revoked(exc):
                print("error: " + str(exc), file=sys.stderr)
                if not args.dry_run:
                    write_pause(args.state_dir, "revoked at login")
                    alert("LifeOS calendar sync PAUSED: the Google login was revoked or expired. "
                          "No calendar writes until the CEO logs in again (S-07). See guides/calendar-sync-job.md.")
                return 3
            print("error: " + str(exc), file=sys.stderr)
            return 4
        if args.reconcile_flags:
            dry = not args.apply
            try:
                code, counts, changed = reconcile_flags(service, args.calendar, args.journal, args.tz, dry, include_titled=args.include_titled)
            except Exception as exc:
                if is_token_revoked(exc):
                    print("error: the Google login was revoked; nothing was changed", file=sys.stderr)
                    return 3
                raise
            print(reconcile_summary(counts, dry))
            if changed and not dry and args.changed_ids_file:
                with open(os.path.expanduser(args.changed_ids_file), "a", encoding="utf-8") as fh:
                    fh.write("".join(i + "\n" for i in changed))
            return code
        mode = display_mode(args.policy, args.privacy_display, alert)
        code, counts = sync(service, args.calendar, args.journal, args.state_dir, alert, args.tz, args.dry_run,
                            args.allow_deletes, args.max_per_run, ceo_ledger=args.require_ceo_ledger, mode=mode)
    print("%s: pushed %d, conflict %d, failed %d (final %d), deleted %d, skipped %d, reconciled %d (display %s)" % (
        "dry run" if args.dry_run else "summary", counts["pushed"], counts["conflict"], counts["failed"],
        counts["final"], counts["deleted"], counts["skipped"], counts["reconciled"], mode))
    return code


if __name__ == "__main__":
    sys.exit(main())
