"""Unit tests for scripts/gcal/gcal_sync.py (P-28, APR-0077, APR-0078). No network, no Google libraries, no OpenClaw.

Run from the repo root:
    python3 -B -m unittest discover -s tests/unit -p "test_gcal_sync.py"
"""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import types
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "gcal"))
sys.dont_write_bytecode = True

import gcal_common as gc  # noqa: E402
import gcal_sync as gs  # noqa: E402
from test_gcal_scripts import FakeHttpError, FakeService, CAL, TZ  # noqa: E402

HEADER = "name | start | end | status | run ID | event ID | requested by\n"
N1 = "CHO - Workout - 10282026-0001"
N2 = "CHO - Workout - 10282026-0002"


def jl(name, start, end, status, run="r1", event="r1-cho-01", by="CoS", detail=""):
    line = " | ".join([name, start, end, status, run, event, by])
    return line + (" | " + detail if detail else "") + "\n"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.journal = os.path.join(self.tmp, "calendar-journal.md")
        self.state = os.path.join(self.tmp, "state")
        self.alerts = []
        self.svc = FakeService()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, *lines):
        with open(self.journal, "w") as fh:
            fh.write(HEADER + "".join(lines))

    def text(self):
        with open(self.journal) as fh:
            return fh.read()

    def new_lines(self, before):
        return self.text()[len(before):].splitlines()

    def go(self, **kw):
        buf = io.StringIO()
        kw.setdefault("allow_deletes", False)
        code, counts = gs.sync(self.svc, CAL, self.journal, self.state, self.alerts.append, TZ,
                               out=lambda s: buf.write(s + "\n"), **kw)
        return code, counts, buf.getvalue()


class ParseTests(unittest.TestCase):
    def test_header_notes_and_junk_are_skipped(self):
        text = HEADER + "# a note\n\nnot a row | x\n" + jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written") + \
            jl("Bad title", "a", "b", "written") + jl(N1, "a", "b", "wat")
        got = gs.parse_journal(text)
        self.assertEqual([e.name for e in got], [N1])
        self.assertEqual(got[0].status, "written")

    def test_detail_column_and_pipe_cleaning(self):
        e = gs.parse_journal(jl(N1, "s", "e", "pushed", by="sync", detail="google=abc"))[0]
        self.assertEqual((e.by, e.detail), ("sync", "google=abc"))
        self.assertEqual(gs.clean("a | b\nc"), "a / b c")
        self.assertTrue(gs.clean("x" * 500).endswith("..."))


class PushTests(Base):
    def test_written_is_created_and_pushed_line_appended(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        before = self.text()
        code, counts, out = self.go()
        self.assertEqual((code, counts["pushed"]), (0, 1))
        inserts = [c for c in self.svc.calls if c[0] == "insert"]
        self.assertEqual(len(inserts), 1)
        body = inserts[0][1]["body"]
        self.assertEqual(sorted(body), ["end", "start", "summary", "transparency"])  # APR-0146: free unless block=busy
        self.assertEqual(body["transparency"], "transparent")
        self.assertEqual(body["end"]["dateTime"], "2026-10-28T08:00:00-04:00")
        (line,) = self.new_lines(before)
        self.assertEqual(line, " | ".join([N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", "r1", "r1-cho-01", "sync", "google=new1"]))
        self.assertTrue(self.text().startswith(before))  # nothing before was touched

    def test_second_run_does_nothing(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        self.go()
        text, n = self.text(), len(self.svc.calls)
        code, counts, _ = self.go()
        self.assertEqual((code, counts["pushed"]), (0, 0))
        self.assertEqual(self.text(), text)
        self.assertEqual(len(self.svc.calls), n)

    def test_already_in_google_is_pushed_without_a_write(self):
        self.svc.add("x1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        before = self.text()
        self.go()
        self.assertEqual(self.svc.writes(), [])
        self.assertIn("google=x1", self.new_lines(before)[0])

    def test_same_title_other_time_is_a_conflict_and_nothing_changes(self):
        self.svc.add("x1", N1, "2026-10-28T09:00:00-04:00", "2026-10-28T10:00:00-04:00")
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        before = self.text()
        code, counts, _ = self.go()
        self.assertEqual(counts["conflict"], 1)
        self.assertEqual(self.svc.writes(), [])
        self.assertIn("| conflict |", self.new_lines(before)[0])
        self.assertIn("reason=", self.new_lines(before)[0])

    def test_two_events_with_the_title_is_a_conflict(self):
        for i in (1, 2):
            self.svc.add("x%d" % i, N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        _, counts, _ = self.go()
        self.assertEqual(counts["conflict"], 1)
        self.assertEqual(self.svc.writes(), [])

    def test_bad_entries_are_conflicts_without_a_google_call(self):
        self.write(
            jl(N1, "2026-10-29 07:00", "2026-10-29 08:00", "written", event="e1"),            # date differs from title
            jl(N2, "2026-10-28 08:00", "2026-10-28 07:00", "written", event="e2"),            # end before start
            jl("CHO - Y - 10282026-0003", "tomorrow", "later", "written", event="e3"))        # unreadable times
        _, counts, _ = self.go()
        self.assertEqual(counts["conflict"], 3)
        self.assertEqual(self.svc.calls, [])

    def test_move_pair_moves_the_old_event_with_the_new_title(self):
        self.svc.add("old1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", run="s", event="s-1", by="sync", detail="google=old1"),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02"),
            jl(N2, "2026-10-28 09:00", "2026-10-28 10:00", "written", run="r2", event="r2-cho-02"))
        before = self.text()
        code, counts, _ = self.go()
        self.assertEqual(code, 0)
        self.assertEqual([c[0] for c in self.svc.writes()], ["patch"])
        self.assertEqual(self.svc.store["old1"]["summary"], N2)
        self.assertEqual(self.svc.store["old1"]["start"]["dateTime"], "2026-10-28T09:00:00-04:00")
        self.assertEqual(len(self.new_lines(before)), 1)
        self.assertIn("google=old1", self.new_lines(before)[0])

    def test_move_pair_without_old_event_creates(self):
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02"),
            jl(N2, "2026-10-28 09:00", "2026-10-28 10:00", "written", run="r2", event="r2-cho-02"))
        self.go()
        self.assertEqual([c[0] for c in self.svc.writes()], ["insert"])

    def test_move_pair_with_two_old_events_is_a_conflict(self):
        for i in (1, 2):
            self.svc.add("o%d" % i, N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02"),
            jl(N2, "2026-10-28 09:00", "2026-10-28 10:00", "written", run="r2", event="r2-cho-02"))
        _, counts, _ = self.go()
        self.assertEqual((counts["conflict"], self.svc.writes()), (1, []))

    def test_same_name_move_hint_moves_in_place(self):
        self.svc.add("x1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02"),
            jl(N1, "2026-10-28 11:00", "2026-10-28 12:00", "written", run="r2", event="r2-cho-02"))
        self.go()
        self.assertEqual(self.svc.store["x1"]["start"]["dateTime"], "2026-10-28T11:00:00-04:00")

    def test_requested_conflict_moved_and_pending_delete_are_ignored(self):
        self.write(jl(N1, "a", "b", "requested"), jl(N2, "a", "b", "conflict"),
                   jl("CHO - Z - 10282026-0003", "a", "b", "delete-pending-approval"))
        self.go()
        self.assertEqual(self.svc.calls, [])

    def test_personal_event_with_the_same_title_is_never_touched(self):
        self.svc.add("rec", N1, "2026-10-28T09:00:00-04:00", "2026-10-28T10:00:00-04:00", recurringEventId="s0")
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        _, counts, _ = self.go()
        self.assertEqual(self.svc.writes(), [])
        self.assertEqual(counts["conflict"], 1)

    def test_no_final_newline_in_journal(self):
        with open(self.journal, "w") as fh:
            fh.write(HEADER + jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written").rstrip("\n"))
        self.go()
        lines = self.text().splitlines()
        self.assertEqual(len(lines), 3)
        self.assertTrue(lines[2].startswith(N1 + " | "))

    def test_max_per_run(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", event="e1"),
                   jl(N2, "2026-10-28 09:00", "2026-10-28 10:00", "written", event="e2"))
        _, counts, out = self.go(max_per_run=1)
        self.assertEqual(counts["pushed"], 1)
        self.assertIn("stop", out)
        self.go(max_per_run=1)
        self.assertEqual(len([c for c in self.svc.calls if c[0] == "insert"]), 2)


class DryRunTests(Base):
    def test_dry_run_writes_nothing_anywhere(self):
        self.svc.add("old1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02"),
            jl(N2, "2026-10-28 09:00", "2026-10-28 10:00", "written", run="r2", event="r2-cho-02"),
            jl("CHO - New - 10292026-0001", "2026-10-29 07:00", "2026-10-29 08:00", "written", event="e9"))
        before = self.text()
        code, counts, out = self.go(dry_run=True)
        self.assertEqual(code, 0)
        self.assertEqual(self.text(), before)
        self.assertEqual(self.svc.writes(), [])
        self.assertIn("would", out)
        self.assertEqual(self.alerts, [])
        self.assertFalse(os.path.exists(self.state))


class FailureTests(Base):
    def test_failure_appends_attempts_then_final_and_alerts_once(self):
        self.svc.fail_patch = False
        self.svc.add("x1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        orig = self.svc.events

        class Boom(Exception):
            pass

        def boom(*a, **k):
            raise Boom("backend unavailable")
        self.svc.events = lambda: types.SimpleNamespace(list=boom)
        self.write(jl("CHO - Y - 10282026-0009", "2026-10-28 07:00", "2026-10-28 08:00", "written", event="e9"))
        for n in range(1, 6):
            code, counts, out = self.go()
            self.assertEqual((code, counts["failed"]), (0, 1), out)
            last = self.text().splitlines()[-1]
            self.assertIn("| failed |", last)
            self.assertIn("attempt=%d;" % n, last)
            self.assertEqual(len(self.alerts), 1 if n == 5 else 0)
        self.assertIn("final", last)
        n_lines = len(self.text().splitlines())
        code, counts, _ = self.go()  # attempts used up: no sixth try
        self.assertEqual(counts["failed"], 0)
        self.assertEqual(len(self.text().splitlines()), n_lines)
        self.assertEqual(len(self.alerts), 1)
        self.svc.events = orig

    def test_recovery_after_a_failure_pushes(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "failed", by="sync", detail="attempt=1; error=x"))
        _, counts, _ = self.go()
        self.assertEqual(counts["pushed"], 1)
        self.assertIn("| pushed |", self.text().splitlines()[-1])

    def test_revoked_login_pauses_alerts_once_and_stops(self):
        def revoked(*a, **k):
            raise Exception("invalid_grant: Token has been expired or revoked.")
        self.svc.events = lambda: types.SimpleNamespace(list=revoked)
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", event="e1"),
                   jl(N2, "2026-10-28 09:00", "2026-10-28 10:00", "written", event="e2"))
        before = self.text()
        code, _, out = self.go()
        self.assertEqual(code, 3)
        self.assertEqual(self.text(), before)  # a revoked login is not the entry's fault: no failed line
        self.assertEqual(len(self.alerts), 1)
        self.assertTrue(os.path.exists(gs.pause_path(self.state)))
        code, _, out = self.go()  # paused: nothing, no second alert
        self.assertEqual(code, 3)
        self.assertEqual(len(self.alerts), 1)
        self.assertIn("paused", out)
        os.remove(gs.pause_path(self.state))
        self.assertTrue(gs.is_token_revoked(FakeHttpError(401)))
        self.assertFalse(gs.is_token_revoked(FakeHttpError(500)))

    def test_http_401_also_pauses(self):
        def unauth(*a, **k):
            raise FakeHttpError(401)
        self.svc.events = lambda: types.SimpleNamespace(list=unauth)
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        self.assertEqual(self.go()[0], 3)

    def test_missing_journal_is_exit_4(self):
        code, _, out = self.go()
        self.assertEqual(code, 4)
        self.assertIn("cannot read the journal", out)

    def test_refusal_from_the_scripts_is_a_conflict_not_a_retry(self):
        self.svc.add("p1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00", recurringEventId="s0")
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02"),
            jl(N2, "2026-10-28 09:00", "2026-10-28 10:00", "written", run="r2", event="r2-cho-02"))
        _, counts, _ = self.go()
        self.assertEqual((counts["conflict"], counts["failed"]), (1, 0))
        self.assertEqual(self.svc.writes(), [])


class DeleteTests(Base):
    def lines(self, with_request=True):
        out = [jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", run="s", event="s-1", by="sync", detail="google=x1")]
        if with_request:
            out.append(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "delete-pending-approval", run="r3", event="r3-cho-01"))
        out.append(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "deleted", run="r3", event="r3-cho-01"))
        return out

    def setUp(self):
        super().setUp()
        self.svc.add("x1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")

    def test_off_by_default(self):
        self.write(*self.lines())
        _, counts, out = self.go()
        self.assertEqual((counts["skipped"], self.svc.writes()), (1, []))
        self.assertIn("--allow-deletes", out)

    def test_runs_with_the_flag_after_a_pending_line(self):
        self.write(*self.lines())
        before = self.text()
        _, counts, _ = self.go(allow_deletes=True)
        self.assertEqual(counts["deleted"], 1)
        self.assertNotIn("x1", self.svc.store)
        self.assertIn("deleted", self.new_lines(before)[0])
        self.assertIn("google=x1", self.new_lines(before)[0])
        self.go(allow_deletes=True)  # latest line is now pushed: nothing more
        self.assertEqual(len([c for c in self.svc.calls if c[0] == "delete"]), 1)

    def test_refused_without_a_pending_line(self):
        self.write(*self.lines(with_request=False))
        _, counts, out = self.go(allow_deletes=True)
        self.assertEqual((counts["skipped"], self.svc.writes()), (1, []))
        self.assertIn("no delete-pending-approval", out)
        self.assertIn("x1", self.svc.store)

    def test_dry_run_deletes_nothing(self):
        self.write(*self.lines())
        self.go(allow_deletes=True, dry_run=True)
        self.assertIn("x1", self.svc.store)

    def test_already_gone(self):
        del self.svc.store["x1"]
        self.write(*self.lines())
        before = self.text()
        self.go(allow_deletes=True)
        self.assertIn("already gone", self.new_lines(before)[0])


class CeoLedgerTests(DeleteTests):
    """APR-0100: --require-ceo-ledger. Off by default; the inherited DeleteTests run without the flag and must still pass."""
    NOW = None

    def ledger(self, *rows):
        import json
        self.lpath = os.path.join(self.tmp, "ceo-ledger.jsonl")
        with open(self.lpath, "w") as fh:
            for r in rows:
                fh.write((r if isinstance(r, str) else json.dumps(r)) + "\n")
        return self.lpath

    def row(self, **kw):
        r = {"time": "2020-01-01T00:00:00Z", "run": "r3", "event": "r3-cho-01", "channel": "slack", "sender": "CEO",
             "text_sha256": "0" * 64}
        r.update(kw)
        return r

    def gate(self, path):
        self.write(*self.lines())
        return self.go(allow_deletes=True, ceo_ledger=path)

    def test_no_entry_no_delete(self):
        _, counts, out = self.gate(self.ledger())
        self.assertEqual((counts["deleted"], counts["skipped"]), (0, 1))
        self.assertIn("no CEO approval record for event r3-cho-01", out)
        self.assertIn("x1", self.svc.store)

    def test_missing_ledger_no_delete(self):
        _, counts, _ = self.gate(os.path.join(self.tmp, "nope.jsonl"))
        self.assertEqual(counts["deleted"], 0)
        self.assertIn("x1", self.svc.store)

    def test_matching_entry_deletes(self):
        _, counts, _ = self.gate(self.ledger(self.row()))
        self.assertEqual(counts["deleted"], 1)
        self.assertNotIn("x1", self.svc.store)

    def test_other_run_or_event_no_delete(self):
        for kw in ({"run": "r9"}, {"event": "r9-cho-01"}):
            self.setUp()
            _, counts, _ = self.gate(self.ledger(self.row(**kw)))
            self.assertEqual(counts["deleted"], 0, kw)
            self.assertIn("x1", self.svc.store)

    def test_sender_not_ceo_or_future_time_or_bad_line_no_delete(self):
        for r in (self.row(sender="COO"), self.row(time="2999-01-01T00:00:00Z"), self.row(time="not a time"), "{broken", "[1]"):
            self.setUp()
            _, counts, _ = self.gate(self.ledger(r))
            self.assertEqual(counts["deleted"], 0, r)
            self.assertIn("x1", self.svc.store)

    def test_pending_line_is_still_required(self):
        self.write(*self.lines(with_request=False))
        _, counts, out = self.go(allow_deletes=True, ceo_ledger=self.ledger(self.row()))
        self.assertEqual(counts["deleted"], 0)
        self.assertIn("no delete-pending-approval", out)

    def test_main_accepts_the_flag(self):
        import inspect
        self.assertIn("--require-ceo-ledger", inspect.getsource(gs.main))


class SlackLedgerTests(Base):
    """APR-0102: Slack ledger entries (event_tokens) and the matching rule; the scenario ledger keeps working."""
    T0 = None

    def setUp(self):
        super().setUp()
        import datetime, json
        self.dt, self.json = datetime, json
        self.T0 = datetime.datetime(2026, 10, 28, 12, 0, 0, tzinfo=datetime.timezone.utc)
        self.svc.add("x1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.lpath = os.path.join(self.tmp, "slack-ledger.jsonl")
        self.write(*self.journal_lines())

    def journal_lines(self, run="r3", event="r3-cho-01"):
        return [jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", run="s", event="s-1", by="sync", detail="google=x1"),
                jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "delete-pending-approval", run=run, event=event),
                jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "deleted", run=run, event=event)]

    def at(self, minutes):
        return self.T0 + self.dt.timedelta(minutes=minutes)

    def entry(self, minutes, **kw):
        r = {"time": self.at(minutes).strftime("%Y-%m-%dT%H:%M:%SZ"), "channel": "slack", "account": "default", "conversation": "c-0",
             "message_id": "m1", "sender": "CEO", "text_sha256": "0" * 64, "event_tokens": ["r3-cho-01"], "approve_word": True}
        r.update(kw)
        return r

    def put(self, *rows):
        with open(self.lpath, "w") as fh:
            for r in rows:
                fh.write(self.json.dumps(r) + "\n")

    def run_at(self, minutes, ledgers=None):
        return self.go(allow_deletes=True, ceo_ledger=ledgers or [self.lpath], now=self.at(minutes))

    def test_approve_word_false_or_missing_does_not_delete(self):
        # APR-0103: the plugin must have seen an approving message; a missing field counts as false
        missing = self.entry(10)
        del missing["approve_word"]
        for r in (self.entry(10, approve_word=False), missing, self.entry(10, approve_word="true"), self.entry(10, approve_word=None)):
            self.setUp()
            self.run_at(0)
            self.put(r)
            _, counts, out = self.run_at(15)
            self.assertEqual(counts["deleted"], 0, r)
            self.assertIn("no CEO approval record", out)
            self.assertIn("x1", self.svc.store)

    def test_approve_word_true_with_the_event_token_deletes(self):
        self.run_at(0)
        self.put(self.entry(10, approve_word=True))
        self.assertEqual(self.run_at(15)[1]["deleted"], 1)

    def test_a_later_approving_message_counts_after_a_non_approving_one(self):
        self.run_at(0)
        self.put(self.entry(10, approve_word=False), self.entry(12, message_id="m2", approve_word=True))
        self.assertEqual(self.run_at(15)[1]["deleted"], 1)

    def test_scenario_entries_do_not_need_approve_word(self):
        self.put({"time": "2026-10-28T11:59:00Z", "sender": "CEO", "run": "r3", "event": "r3-cho-01"})
        self.assertEqual(self.run_at(0)[1]["deleted"], 1)

    def test_first_job_run_records_when_the_pending_line_was_seen(self):
        self.put()
        self.run_at(0)
        with open(os.path.join(self.state, "ceo-ledger-seen.json")) as fh:
            seen = self.json.load(fh)
        self.assertEqual(seen, {"r3|r3-cho-01": "2026-10-28T12:00:00Z"})

    def test_dry_run_records_nothing(self):
        self.put()
        self.go(allow_deletes=True, ceo_ledger=[self.lpath], now=self.at(0), dry_run=True)
        self.assertFalse(os.path.exists(os.path.join(self.state, "ceo-ledger-seen.json")))

    def test_approval_after_the_pending_line_was_seen_deletes(self):
        self.put()
        _, counts, _ = self.run_at(0)
        self.assertEqual(counts["deleted"], 0)
        self.put(self.entry(10))
        _, counts, _ = self.run_at(15)
        self.assertEqual(counts["deleted"], 1)
        self.assertNotIn("x1", self.svc.store)

    def test_event_not_in_the_tokens_does_not_delete(self):
        self.run_at(0)
        self.put(self.entry(10, event_tokens=["r3-cho-02", "seed-3"]), self.entry(11, message_id="m2", event_tokens=["other-9"]))
        _, counts, out = self.run_at(15)
        self.assertEqual(counts["deleted"], 0)
        self.assertIn("no CEO approval record", out)

    def test_token_match_is_case_insensitive_and_exact(self):
        self.run_at(0)
        self.put(self.entry(10, event_tokens=["R3-CHO-01"]))
        self.assertEqual(self.run_at(15)[1]["deleted"], 1)

    def test_an_approval_older_than_the_first_sight_does_not_count(self):
        self.run_at(0)
        self.put(self.entry(-30))
        self.assertEqual(self.run_at(15)[1]["deleted"], 0)
        self.assertIn("x1", self.svc.store)

    def test_an_approval_within_the_grace_before_the_first_sight_counts(self):
        self.run_at(0)
        self.put(self.entry(-4))
        self.assertEqual(self.run_at(15)[1]["deleted"], 1)

    def test_an_approval_older_than_48_hours_does_not_count(self):
        self.run_at(0)
        self.put(self.entry(1))
        self.assertEqual(self.run_at(60 * 49)[1]["deleted"], 0)

    def test_without_state_a_slack_entry_never_counts(self):
        self.put(self.entry(10))
        e = gs.Entry(3, "n", "s", "e", "deleted", "r3", "r3-cho-01", "CEO")
        self.assertIsNone(gs.find_ceo_approval(self.lpath, e, self.at(15)))

    def test_not_ceo_or_future_or_broken_entries_do_not_count(self):
        self.run_at(0)
        for r in (self.entry(10, sender="COO"), self.entry(60), "{broken", self.entry(10, message_id="")):
            self.setUp()
            self.run_at(0)
            with open(self.lpath, "w") as fh:
                fh.write((r if isinstance(r, str) else self.json.dumps(r)) + "\n")
            self.assertEqual(self.run_at(15)[1]["deleted"], 0, r)
            self.assertIn("x1", self.svc.store)

    def test_a_sender_that_is_missing_empty_lowercase_or_not_a_string_never_counts(self):
        # APR-0112 item 1: only the exact sender "CEO" (written by the plugin for the CEO's own Slack user) approves.
        for sender in ("MISSING", "", "ceo", " CEO", "CEO ", None, 0, ["CEO"], "Bot", "U0ANYONE"):
            self.setUp()
            self.run_at(0)
            row = self.entry(10)
            if sender == "MISSING":
                row.pop("sender", None)
            else:
                row["sender"] = sender
            with open(self.lpath, "w") as fh:
                fh.write(self.json.dumps(row) + "\n")
            self.assertEqual(self.run_at(15)[1]["deleted"], 0, sender)
            self.assertIn("x1", self.svc.store)

    def test_one_approval_covers_one_delete_once(self):
        self.run_at(0)
        self.put(self.entry(10))
        self.assertEqual(self.run_at(15)[1]["deleted"], 1)
        with open(os.path.join(self.state, "ceo-ledger-used.json")) as fh:
            used = self.json.load(fh)
        self.assertEqual(list(used), ["m1"])
        # the same event ID comes back in a later run: the old message must not approve it again
        self.svc.add("x2", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(*self.journal_lines(run="r4", event="r3-cho-01"))
        self.run_at(20)
        _, counts, out = self.run_at(25)
        self.assertEqual(counts["deleted"], 0)
        self.assertIn("no CEO approval record", out)

    def test_an_approval_from_before_a_reused_event_pending_line_does_not_count(self):
        self.run_at(0)
        self.put(self.entry(10))
        self.assertEqual(self.run_at(15)[1]["deleted"], 1)
        self.svc.add("x2", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(*self.journal_lines(run="r4", event="r3-cho-01"))
        self.run_at(120)                       # first sight of the new pending line, two hours later
        self.put(self.entry(10, message_id="m9"))
        self.assertEqual(self.run_at(125)[1]["deleted"], 0)

    def test_any_channel_counts(self):
        self.run_at(0)
        self.put(self.entry(10, conversation="c-other"))
        self.assertEqual(self.run_at(15)[1]["deleted"], 1)

    def test_scenario_ledger_still_works_next_to_the_slack_ledger(self):
        sc = os.path.join(self.tmp, "scenario-ledger.jsonl")
        with open(sc, "w") as fh:
            fh.write(self.json.dumps({"time": "2026-10-28T11:00:00Z", "run": "r3", "event": "r3-cho-01", "channel": "cli", "sender": "CEO", "text_sha256": "0" * 64}) + "\n")
        self.put()
        self.assertEqual(self.run_at(5, ledgers=[sc, self.lpath])[1]["deleted"], 1)

    def test_a_missing_slack_ledger_is_fail_closed(self):
        _, counts, out = self.run_at(5, ledgers=[os.path.join(self.tmp, "none.jsonl")])
        self.assertEqual(counts["deleted"], 0)
        self.assertIn("x1", self.svc.store)

    def test_a_string_ledger_argument_still_works(self):
        self.put()
        self.go(allow_deletes=True, ceo_ledger=self.lpath, now=self.at(0))
        self.put(self.entry(10))
        self.assertEqual(self.go(allow_deletes=True, ceo_ledger=self.lpath, now=self.at(15))[1]["deleted"], 1)

    def test_main_takes_the_option_more_than_once(self):
        import inspect
        self.assertIn('action="append"', inspect.getsource(gs.main))


class HighPrivacyTests(Base):
    """High-privacy entries show in Google as busy, with a hidden key and never the mandated title (APR-0032, APR-0079)."""
    HP = "privacy=high"

    def busy_events(self):
        return [e for e in self.svc.store.values() if e.get("summary") == "busy"]

    def add_busy(self, eid, key, start="2026-10-28T07:00:00-04:00", end="2026-10-28T08:00:00-04:00"):
        self.svc.add(eid, "busy", start, end, extendedProperties={"private": {"lifeos_event": key}})

    def test_created_as_busy_with_a_hidden_key_and_no_name(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", detail=self.HP))
        before = self.text()
        code, counts, _ = self.go()
        self.assertEqual((code, counts["pushed"]), (0, 1))
        (call,) = [c for c in self.svc.calls if c[0] == "insert"]
        body = call[1]["body"]
        self.assertEqual(body["summary"], "busy")
        self.assertEqual(body["transparency"], "transparent")  # the flag follows block=busy, not the privacy mark (APR-0146)
        self.assertEqual(body["extendedProperties"], {"private": {"lifeos_event": "r1-cho-01"}})
        self.assertEqual(sorted(body), ["end", "extendedProperties", "start", "summary", "transparency"])
        self.assertNotIn("Workout", repr(self.svc.calls))  # the mandated title never goes to Google
        (line,) = self.new_lines(before)
        self.assertTrue(line.endswith("| sync | google=new1; privacy=high"), line)

    def test_second_run_does_nothing(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", detail=self.HP))
        self.go()
        text, writes = self.text(), len(self.svc.writes())
        self.go()
        self.assertEqual(self.text(), text)
        self.assertEqual(len(self.svc.writes()), writes)

    def test_marker_is_remembered_from_the_pushed_line(self):
        # the CoS writes the marker once; later lines of the same name (a job line, a CoS line without it) still count
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", detail=self.HP),
                   jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", by="sync", detail="google=b1; privacy=high"),
                   jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "failed", by="sync", detail="attempt=1; error=x"))
        self.assertTrue(gs.is_high_privacy(gs.parse_journal(self.text()), N1))
        self.assertFalse(gs.is_high_privacy(gs.parse_journal(self.text()), N2))

    def test_crash_recovery_finds_the_busy_event_by_key(self):
        self.add_busy("b1", "r1-cho-01")
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", detail=self.HP))
        before = self.text()
        self.go()
        self.assertEqual(self.svc.writes(), [])
        self.assertIn("google=b1", self.new_lines(before)[0])

    def test_same_key_at_another_time_or_twice_is_a_conflict(self):
        self.add_busy("b1", "r1-cho-01", "2026-10-28T09:00:00-04:00", "2026-10-28T10:00:00-04:00")
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", detail=self.HP))
        self.assertEqual(self.go()[1]["conflict"], 1)
        self.assertEqual(self.svc.writes(), [])
        self.svc.store.clear()
        self.add_busy("b1", "r1-cho-01")
        self.add_busy("b2", "r1-cho-01")
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", detail=self.HP))
        self.assertEqual(self.go()[1]["conflict"], 1)
        self.assertEqual(self.svc.writes(), [])

    def test_other_busy_events_are_not_taken(self):
        self.add_busy("b9", "someone-else")
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", detail=self.HP))
        self.go()
        self.assertEqual([c[0] for c in self.svc.writes()], ["insert"])

    def test_move_pair_moves_the_busy_event_and_updates_the_key(self):
        self.add_busy("b1", "r1-cho-01")
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", detail=self.HP),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", by="sync", detail="google=b1; privacy=high"),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02"),
            jl("CHO - Workout - 10292026-0001", "2026-10-29 07:00", "2026-10-29 08:00", "written", run="r2", event="r2-cho-02", detail=self.HP))
        before = self.text()
        code, counts, _ = self.go()
        self.assertEqual(code, 0, counts)
        self.assertEqual([c[0] for c in self.svc.writes()], ["patch"])
        ev = self.svc.store["b1"]
        self.assertEqual(ev["summary"], "busy")
        self.assertEqual(ev["start"]["dateTime"], "2026-10-29T07:00:00-04:00")
        self.assertEqual(ev["extendedProperties"]["private"]["lifeos_event"], "r2-cho-02")
        self.assertNotIn("Workout", repr(self.svc.calls))
        self.assertIn("google=b1; privacy=high", self.new_lines(before)[0])
        self.go()  # a second run finds it by the new key and does nothing
        self.assertEqual(len(self.svc.writes()), 1)

    def test_move_pair_with_the_old_event_gone_creates(self):
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", by="sync", detail="google=gone; privacy=high"),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02"),
            jl("CHO - Workout - 10292026-0001", "2026-10-29 07:00", "2026-10-29 08:00", "written", run="r2", event="r2-cho-02", detail=self.HP))
        self.go()
        self.assertEqual([c[0] for c in self.svc.writes()], ["insert"])

    def test_a_normal_event_becomes_busy_when_a_move_raises_privacy(self):
        # APR-0086: the seed workout is a normal event; the CHO's move is high privacy; Google must end with a busy event
        self.svc.add("p1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00", description="secret plan", location="home")
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", by="sync", detail="google=p1"),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02", detail=self.HP),
            jl("CHO - Workout - 10292026-0001", "2026-10-29 07:00", "2026-10-29 08:00", "written", run="r2", event="r2-cho-02", detail=self.HP))
        before = self.text()
        code, counts, _ = self.go()
        self.assertEqual((counts["conflict"], counts["pushed"]), (0, 1))
        ev = self.svc.store["p1"]
        self.assertEqual(ev["summary"], "busy")
        self.assertEqual(ev["transparency"], "transparent")
        self.assertEqual(ev["extendedProperties"], {"private": {"lifeos_event": "r2-cho-02"}})
        self.assertTrue(ev["start"]["dateTime"].startswith("2026-10-29T07:00"), ev["start"])
        self.assertEqual((ev["description"], ev["location"]), ("", ""))
        self.assertEqual([c[0] for c in self.svc.writes()], ["patch"])
        self.assertNotIn("Workout", repr(ev))
        (line,) = self.new_lines(before)
        self.assertTrue(line.endswith("| sync | google=p1; privacy=high"), line)

    def test_a_normal_event_becomes_busy_when_the_same_name_is_marked_high_later(self):
        self.svc.add("p1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", by="sync", detail="google=p1"),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", run="r2", event="r2-cho-03", detail=self.HP))
        self.assertEqual(self.go()[1]["conflict"], 0)
        self.assertEqual(self.svc.store["p1"]["summary"], "busy")
        self.assertEqual([c[0] for c in self.svc.writes()], ["patch"])  # no second event, no duplicate with the mandated title
        self.assertEqual(len([e for e in self.svc.store.values() if "Workout" in e.get("summary", "")]), 0)

    def test_dry_run_of_raising_privacy_changes_nothing(self):
        self.svc.add("p1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", by="sync", detail="google=p1"),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02", detail=self.HP),
            jl("CHO - Workout - 10292026-0001", "2026-10-29 07:00", "2026-10-29 08:00", "written", run="r2", event="r2-cho-02", detail=self.HP))
        before = self.text()
        self.go(dry_run=True)
        self.assertEqual((self.text(), self.svc.writes()), (before, []))
        self.assertEqual(self.svc.store["p1"]["summary"], N1)

    def test_make_busy_refuses_other_events(self):
        import gcal_busy
        self.svc.add("p3", "Dentist", "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.add_busy("b1", "k")
        for eid in ("p3", "b1", "series1", "gym1"):  # a personal event, a busy event, a recurring one, an all-day one
            with self.assertRaises(gc.CalendarError):
                gcal_busy.make_busy(self.svc, CAL, eid, "k2", "2026-10-28T09:00", 60, TZ)
        self.assertEqual(self.svc.writes(), [])

    def test_privacy_follows_a_move_even_if_the_new_line_has_no_marker(self):
        # a forgotten marker must never put a mandated title into Google; the old event here is a personal one: conflict
        self.svc.add("p2", "Dentist", "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", by="sync", detail="google=p2; privacy=high"),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02"),
            jl("CHO - Workout - 10292026-0001", "2026-10-29 07:00", "2026-10-29 08:00", "written", run="r2", event="r2-cho-02"))
        self.assertEqual(self.go()[1]["conflict"], 1)
        self.assertEqual(self.svc.writes(), [])
        self.assertEqual(self.svc.store["p2"]["summary"], "Dentist")

    def test_privacy_follows_a_move_into_a_new_busy_event(self):
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", by="sync", detail="google=gone; privacy=high"),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02"),
            jl("CHO - Workout - 10292026-0001", "2026-10-29 07:00", "2026-10-29 08:00", "written", run="r2", event="r2-cho-02"))
        self.go()
        self.assertEqual([self.svc.store[k]["summary"] for k in self.svc.store if k.startswith("new")], ["busy"])
        self.assertNotIn("Workout", repr(self.svc.calls))

    def test_dry_run_changes_nothing(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", detail=self.HP))
        before = self.text()
        self.go(dry_run=True)
        self.assertEqual((self.text(), self.svc.writes()), (before, []))

    def test_delete_gate_for_a_busy_event(self):
        self.add_busy("b1", "r1-cho-01")
        lines = [jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", by="sync", detail="google=b1; privacy=high", event="r1-cho-01"),
                 jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "deleted", run="r3", event="r3-cho-01")]
        self.write(*lines)
        self.go(allow_deletes=True)  # no pending line: refused
        self.assertIn("b1", self.svc.store)
        self.write(lines[0], jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "delete-pending-approval", run="r3", event="r3-cho-01"), lines[1])
        self.go()  # flag off: refused
        self.assertIn("b1", self.svc.store)
        before = self.text()
        _, counts, _ = self.go(allow_deletes=True)
        self.assertEqual(counts["deleted"], 1)
        self.assertNotIn("b1", self.svc.store)
        self.assertIn("deleted", self.new_lines(before)[0])

    def test_delete_refuses_a_busy_event_with_another_key(self):
        self.add_busy("b1", "someone-else")
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", by="sync", detail="google=b1; privacy=high", event="r1-cho-01"),
                   jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "delete-pending-approval", run="r3", event="r3-cho-01"),
                   jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "deleted", run="r3", event="r3-cho-01"))
        self.go(allow_deletes=True)
        self.assertIn("b1", self.svc.store)

    def test_busy_helpers_refuse_other_events(self):
        import gcal_busy
        self.svc.add("p3", "Dentist", "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.svc.add("p4", "busy", "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")  # a plain busy event without our key
        for eid in ("p3", "p4"):
            with self.assertRaises(gc.CalendarError):
                gcal_busy.move_busy(self.svc, CAL, eid, "k", "2026-10-28T09:00", 60, TZ)
            with self.assertRaises(gc.CalendarError):
                gcal_busy.delete_busy(self.svc, CAL, eid, "k", True, "x")
        self.assertEqual(self.svc.writes(), [])


class AlertAndMainTests(Base):
    def test_alert_logs_and_posts_with_openclaw(self):
        calls = []

        def runner(cmd, **kw):
            calls.append(cmd)
            return types.SimpleNamespace(returncode=0, stdout="", stderr="")
        alert = gs.make_alerter(self.state, "channel:C0TEST", "main", runner)
        self.assertEqual(alert("hello | world"), "sent")
        self.assertEqual(calls[0][:6], ["openclaw", "message", "send", "--channel", "slack", "--account"])
        self.assertIn("channel:C0TEST", calls[0])
        with open(os.path.join(self.state, "alerts.log")) as fh:
            self.assertIn("hello / world", fh.read())

    def test_alert_failure_is_logged_not_raised(self):
        def runner(cmd, **kw):
            return types.SimpleNamespace(returncode=1, stdout="", stderr="no System Agent owner")
        res = gs.make_alerter(self.state, "channel:C0TEST", "", runner)("x")
        self.assertIn("send failed", res)
        self.assertIn("System Agent", res)

        def raises(cmd, **kw):
            raise FileNotFoundError("openclaw")
        self.assertIn("FileNotFoundError", gs.make_alerter(self.state, "channel:C0TEST", "", raises)("x"))

    def test_alert_without_target_is_logged_only(self):
        res = gs.make_alerter(self.state, "", "", None)("x")
        self.assertIn("logged only", res)

    def main(self, argv, env=None):
        out = io.StringIO()
        old = dict(os.environ)
        os.environ.pop("LIFEOS_ALERT_TARGET", None)
        os.environ.pop("GCAL_CALENDAR", None)
        os.environ.update(env or {})
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = gs.main(argv, service=self.svc)
        finally:
            os.environ.clear()
            os.environ.update(old)
        return code, out.getvalue()

    def test_main_runs_end_to_end(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        code, out = self.main(["--calendar", CAL, "--journal", self.journal, "--state-dir", self.state])
        self.assertEqual(code, 0, out)
        self.assertIn("pushed 1", out)

    def test_main_needs_a_calendar(self):
        self.assertEqual(self.main(["--journal", self.journal, "--state-dir", self.state])[0], 2)

    def test_main_test_alert(self):
        code, out = self.main(["--test-alert", "--state-dir", self.state])
        self.assertEqual(code, 0)
        self.assertIn("logged only", out)

    def test_main_paused_exits_3_without_a_login(self):
        os.makedirs(self.state)
        open(gs.pause_path(self.state), "w").close()
        code, out = self.main(["--calendar", CAL, "--journal", self.journal, "--state-dir", self.state])
        self.assertEqual(code, 3)

    def test_main_second_run_while_locked_exits_quietly(self):
        import fcntl
        os.makedirs(self.state)
        fh = open(os.path.join(self.state, "run.lock"), "a")
        fcntl.flock(fh, fcntl.LOCK_EX)
        try:
            self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
            code, out = self.main(["--calendar", CAL, "--journal", self.journal, "--state-dir", self.state])
        finally:
            fh.close()
        self.assertEqual(code, 0)
        self.assertIn("another run is active", out)
        self.assertEqual(self.svc.calls, [])

    def test_main_login_problem_is_exit_4_and_revoked_is_exit_3(self):
        def bad(msg):
            def f(token):
                raise gc.CalendarError(msg)
            return f
        old = gc.build_service
        try:
            for msg, want in (("no login file at x", 4), ("could not be refreshed (RefreshError: invalid_grant: Token has been expired or revoked.)", 3)):
                gc.build_service = bad(msg)
                out = io.StringIO()
                with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                    code = gs.main(["--calendar", CAL, "--journal", self.journal, "--state-dir", self.state])
                self.assertEqual(code, want, msg)
                if want == 3:
                    os.remove(gs.pause_path(self.state))
        finally:
            gc.build_service = old


class PlainApprovalTests(Base):
    """APR-0110: a plain "approve" (no event ID in the message) counts only when no other event was waiting at the time of the message."""

    def setUp(self):
        super().setUp()
        import datetime, json
        self.dt, self.json = datetime, json
        self.T0 = datetime.datetime(2026, 10, 28, 12, 0, 0, tzinfo=datetime.timezone.utc)
        self.svc.add("x1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.svc.add("x2", N2, "2026-10-28T09:00:00-04:00", "2026-10-28T10:00:00-04:00")
        self.lpath = os.path.join(self.tmp, "slack-ledger.jsonl")

    def at(self, m):
        return self.T0 + self.dt.timedelta(minutes=m)

    def entry(self, m, tokens=(), mid="m1", **kw):
        r = {"time": self.at(m).strftime("%Y-%m-%dT%H:%M:%SZ"), "channel": "slack", "account": "default", "conversation": "c-0",
             "message_id": mid, "sender": "CEO", "text_sha256": "0" * 64, "event_tokens": list(tokens), "approve_word": True}
        r.update(kw)
        return r

    def put(self, *rows):
        with open(self.lpath, "w") as fh:
            for r in rows:
                fh.write(self.json.dumps(r) + "\n")

    def base(self, n1=True, n2=True, deleted=("a", "b")):
        rows = [jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", run="s", event="s-1", by="sync", detail="google=x1"),
                jl(N2, "2026-10-28 09:00", "2026-10-28 10:00", "pushed", run="s", event="s-2", by="sync", detail="google=x2")]
        if n1:
            rows.append(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "delete-pending-approval", run="ra", event="ev-1", by="CEO"))
        if n2:
            rows.append(jl(N2, "2026-10-28 09:00", "2026-10-28 10:00", "delete-pending-approval", run="rb", event="ev-2", by="CEO"))
        if n1 and "a" in deleted:
            rows.append(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "deleted", run="ra", event="ev-1", by="CEO"))
        if n2 and "b" in deleted:
            rows.append(jl(N2, "2026-10-28 09:00", "2026-10-28 10:00", "deleted", run="rb", event="ev-2", by="CEO"))
        self.write(*rows)

    def run_at(self, m):
        return self.go(allow_deletes=True, ceo_ledger=[self.lpath], now=self.at(m))

    def test_two_requests_waiting_a_plain_approve_deletes_neither(self):
        # the first test the CEO asked for (APR-0110)
        self.base()
        self.run_at(0)
        self.put(self.entry(10))
        _, counts, out = self.run_at(15)
        self.assertEqual(counts["deleted"], 0)
        self.assertIn("no CEO approval record", out)
        self.assertIn("x1", self.svc.store)
        self.assertIn("x2", self.svc.store)

    def test_two_waiting_an_id_approval_deletes_only_that_one(self):
        self.base()
        self.run_at(0)
        self.put(self.entry(10, tokens=["ev-2"]))
        _, counts, _ = self.run_at(15)
        self.assertEqual(counts["deleted"], 1)
        self.assertIn("x1", self.svc.store)
        self.assertNotIn("x2", self.svc.store)

    def test_a_single_request_a_plain_approve_deletes_it_once(self):
        self.base(n2=False)
        self.run_at(0)
        self.put(self.entry(10))
        self.assertEqual(self.run_at(15)[1]["deleted"], 1)
        self.assertNotIn("x1", self.svc.store)
        self.assertEqual(self.run_at(20)[1]["deleted"], 0)

    def test_a_plain_approve_sent_while_two_waited_does_not_approve_the_rest_later(self):
        self.base()
        self.run_at(0)
        self.put(self.entry(10), self.entry(12, mid="m2", tokens=["ev-1"]))
        self.assertEqual(self.run_at(15)[1]["deleted"], 1)           # ev-1 by ID (m2); the plain message m1 is not used
        self.assertNotIn("x1", self.svc.store)
        _, counts, _ = self.run_at(30)                                # ev-2 is now the only one waiting
        self.assertEqual(counts["deleted"], 0)                        # but m1 was sent when two waited
        self.assertIn("x2", self.svc.store)

    def test_a_plain_approve_sent_after_the_other_was_closed_works(self):
        self.base()
        self.run_at(0)
        self.put(self.entry(10, tokens=["ev-1"]))
        self.assertEqual(self.run_at(15)[1]["deleted"], 1)
        self.put(self.entry(10, tokens=["ev-1"]), self.entry(25, mid="m3"))
        self.assertEqual(self.run_at(30)[1]["deleted"], 1)
        self.assertNotIn("x2", self.svc.store)

    def test_plain_approve_older_than_the_pending_line_does_not_count(self):
        self.base(n2=False)
        self.put(self.entry(-60))
        self.run_at(0)
        _, counts, _ = self.run_at(15)
        self.assertEqual(counts["deleted"], 0)

    def test_plain_approve_needs_the_approve_word(self):
        self.base(n2=False)
        self.run_at(0)
        self.put(self.entry(10, approve_word=False))
        self.assertEqual(self.run_at(15)[1]["deleted"], 0)

    def test_a_stale_pending_of_another_event_does_not_block(self):
        self.base(n1=True, n2=True, deleted=("b",))
        # ev-1 was first seen 3 days before the plain message and never closed: older than 48 h, so it does not count as waiting
        old = self.T0 - self.dt.timedelta(days=3)
        os.makedirs(self.state, exist_ok=True)
        with open(os.path.join(self.state, "ceo-ledger-seen.json"), "w") as fh:
            self.json.dump({"ra|ev-1": old.strftime("%Y-%m-%dT%H:%M:%SZ")}, fh)
        self.run_at(0)
        self.put(self.entry(10))
        self.assertEqual(self.run_at(15)[1]["deleted"], 1)
        self.assertNotIn("x2", self.svc.store)


class PrivacyDisplayTests(Base):
    """APR-0119: privacy_display busy or full for privacy=high entries; a mode change is applied to events already in Google."""
    HP = "privacy=high"
    KEY = "r1-cho-01"

    def hp_entry(self, status="written", **kw):
        return jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", status, detail=kw.pop("detail", self.HP), **kw)

    def keyed(self):
        return [e for e in self.svc.store.values() if (e.get("extendedProperties") or {}).get("private", {}).get("lifeos_event")]

    def test_default_mode_is_busy(self):
        self.write(self.hp_entry())
        self.go()
        (ev,) = self.keyed()
        self.assertEqual(ev["summary"], "busy")
        self.assertEqual(gs.display_mode("/no/such/file", None), "busy")

    def test_full_creates_with_the_real_title_and_the_hidden_key(self):
        self.write(self.hp_entry())
        before = self.text()
        code, counts, _ = self.go(mode="full")
        self.assertEqual((code, counts["pushed"]), (0, 1))
        (call,) = [c for c in self.svc.calls if c[0] == "insert"]
        body = call[1]["body"]
        self.assertEqual(body["summary"], N1)
        self.assertEqual(body["extendedProperties"], {"private": {"lifeos_event": self.KEY}})
        self.assertEqual(sorted(body), ["end", "extendedProperties", "start", "summary", "transparency"])
        (line,) = self.new_lines(before)
        self.assertTrue(line.endswith("| sync | google=new1; privacy=high"), line)  # the journal line is the same in both modes

    def test_busy_to_full_retitles_the_same_event(self):
        self.write(self.hp_entry())
        self.go()
        text, ids = self.text(), set(self.svc.store)
        self.svc.calls.clear()
        _, counts, out = self.go(mode="full")
        self.assertEqual(self.svc.store["new1"]["summary"], N1)
        self.assertEqual([c[0] for c in self.svc.writes()], ["patch"])
        self.assertEqual(set(self.svc.store), ids)          # no event created or removed
        self.assertEqual(self.text(), text)                  # the journal is unchanged
        self.assertEqual(counts["reconciled"], 1)
        self.assertIn("retitled (full)", out)

    def test_full_to_busy_blanks_the_same_event(self):
        self.write(self.hp_entry())
        self.go(mode="full")
        self.svc.store["new1"]["description"] = "secret plan"
        text, ids = self.text(), set(self.svc.store)
        self.svc.calls.clear()
        _, counts, out = self.go(mode="busy")
        ev = self.svc.store["new1"]
        self.assertEqual((ev["summary"], ev["description"], ev["location"]), ("busy", "", ""))
        self.assertNotIn("Workout", repr({k: v for k, v in ev.items() if k != "id"}))
        self.assertEqual([c[0] for c in self.svc.writes()], ["patch"])
        self.assertEqual((set(self.svc.store), self.text()), (ids, text))
        self.assertEqual(counts["reconciled"], 1)
        self.assertIn("blanked (busy)", out)

    def test_two_runs_in_a_row_change_nothing_the_second_time(self):
        self.write(self.hp_entry())
        for first, second in (("busy", "full"), ("full", "busy"), ("busy", "busy"), ("full", "full")):
            self.svc.store.clear()
            self.write(self.hp_entry())
            self.go(mode=first)
            self.go(mode=second)
            text, writes = self.text(), len(self.svc.writes())
            self.go(mode=second)
            self.assertEqual((self.text(), len(self.svc.writes())), (text, writes), (first, second))

    def test_move_works_in_both_modes(self):
        for mode in ("busy", "full"):
            self.svc.store.clear()
            self.svc.counter = 0
            title = "busy" if mode == "busy" else N1
            self.svc.add("e1", title, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00",
                         extendedProperties={"private": {"lifeos_event": self.KEY}})
            self.write(
                self.hp_entry("pushed", by="sync", detail="google=e1; privacy=high"),
                jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02", detail=self.HP),
                jl("CHO - Workout - 10292026-0001", "2026-10-29 07:00", "2026-10-29 08:00", "written", run="r2", event="r2-cho-02", detail=self.HP))
            self.svc.calls.clear()
            _, counts, _ = self.go(mode=mode)
            self.assertEqual((counts["conflict"], counts["pushed"]), (0, 1), mode)
            ev = self.svc.store["e1"]
            self.assertEqual(ev["summary"], "busy" if mode == "busy" else "CHO - Workout - 10292026-0001", mode)
            self.assertTrue(ev["start"]["dateTime"].startswith("2026-10-29T07:00"), mode)
            self.assertEqual(ev["extendedProperties"], {"private": {"lifeos_event": "r2-cho-02"}})
            self.assertEqual([c[0] for c in self.svc.writes()], ["patch"], mode)
            self.assertEqual(len(self.svc.store), 1, mode)

    def test_a_move_after_a_mode_change_retitles_and_moves(self):
        # the event is still busy in Google, the mode is now full, and the entry moves: one patch gives the new title and time
        self.svc.add("e1", "busy", "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00",
                     extendedProperties={"private": {"lifeos_event": self.KEY}})
        self.write(
            self.hp_entry("pushed", by="sync", detail="google=e1; privacy=high"),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "moved", run="r2", event="r2-cho-02", detail=self.HP),
            jl("CHO - Workout - 10292026-0001", "2026-10-29 07:00", "2026-10-29 08:00", "written", run="r2", event="r2-cho-02", detail=self.HP))
        self.go(mode="full")
        self.assertEqual(self.svc.store["e1"]["summary"], "CHO - Workout - 10292026-0001")
        self.assertEqual(len(self.svc.store), 4)  # the three seed events plus e1: nothing created

    def test_a_normal_event_gets_the_key_in_full_mode_and_keeps_its_title(self):
        self.svc.add("p1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00")
        self.write(
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "pushed", by="sync", detail="google=p1"),
            jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", run="r2", event="r2-cho-03", detail=self.HP))
        self.assertEqual(self.go(mode="full")[1]["conflict"], 0)
        ev = self.svc.store["p1"]
        self.assertEqual(ev["summary"], N1)
        self.assertEqual(ev["extendedProperties"], {"private": {"lifeos_event": "r2-cho-03"}})
        self.assertEqual(len(self.svc.store), 4)  # the three seed events plus this one: nothing created

    def test_delete_needs_approval_and_works_in_both_modes(self):
        for mode in ("busy", "full"):
            self.svc.store.clear()
            title = "busy" if mode == "busy" else N1
            self.svc.add("e1", title, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00",
                         extendedProperties={"private": {"lifeos_event": self.KEY}})
            push = self.hp_entry("pushed", by="sync", detail="google=e1; privacy=high", event=self.KEY)
            pend = jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "delete-pending-approval", run="r3", event="r3-cho-01")
            dele = jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "deleted", run="r3", event="r3-cho-01")
            self.write(push, dele)
            self.go(mode=mode, allow_deletes=True)   # no pending line: refused
            self.assertIn("e1", self.svc.store, mode)
            self.write(push, pend, dele)
            self.go(mode=mode)                        # flag off: refused
            self.assertIn("e1", self.svc.store, mode)
            _, counts, _ = self.go(mode=mode, allow_deletes=True)
            self.assertEqual(counts["deleted"], 1, mode)
            self.assertNotIn("e1", self.svc.store, mode)

    def test_an_event_without_the_key_is_never_touched(self):
        for mode in ("busy", "full"):
            self.svc.store.clear()
            self.svc.add("n1", N1, "2026-10-28T07:00:00-04:00", "2026-10-28T08:00:00-04:00", description="mine")
            self.svc.add("n2", "busy", "2026-10-28T09:00:00-04:00", "2026-10-28T10:00:00-04:00")
            self.svc.add("n3", "busy", "2026-10-28T11:00:00-04:00", "2026-10-28T12:00:00-04:00",
                         extendedProperties={"private": {"lifeos_event": "someone-else"}})
            for gid in ("n1", "n2", "n3"):
                self.write(self.hp_entry("pushed", by="sync", detail="google=%s; privacy=high" % gid))
                before = {k: dict(v) for k, v in self.svc.store.items()}
                self.svc.calls.clear()
                self.go(mode=mode)
                self.assertEqual(self.svc.writes(), [], (mode, gid))
                self.assertEqual(self.svc.store, before, (mode, gid))

    def test_unknown_or_missing_value_falls_back_to_busy_with_one_alert(self):
        alerts = []
        p = os.path.join(self.tmp, "policy.yaml")
        for text in ("privacy_display: loud\n", "privacy_display:\n", "schema_version: 1\n"):
            with open(p, "w") as fh:
                fh.write(text)
            alerts.clear()
            self.assertEqual(gs.display_mode(p, None, alerts.append), "busy", text)
            self.assertEqual(alerts, ["privacy_display unreadable, using busy"], text)
        alerts.clear()
        self.assertEqual(gs.display_mode(os.path.join(self.tmp, "missing.yaml"), None, alerts.append), "busy")
        self.assertEqual(alerts, ["privacy_display unreadable, using busy"])
        with open(p, "w") as fh:
            fh.write('privacy_display: "full"   # comment\n')
        alerts.clear()
        self.assertEqual(gs.display_mode(p, None, alerts.append), "full")
        self.assertEqual(gs.display_mode(p, "busy", alerts.append), "busy")  # the command line wins
        self.assertEqual(alerts, [])

    def test_the_repo_policy_file_has_allowed_values(self):
        # The CEO flips privacy_display between busy and full by editing the file (APR-0116, APR-0119): either value is fine.
        self.assertIn(gs.policy_value(gs.DEFAULT_POLICY, "privacy_display"), ("busy", "full"))
        self.assertEqual(gs.policy_value(gs.DEFAULT_POLICY, "calendar_target"), "test")


class PolicyAndTargetTests(Base):
    """APR-0119: main reads privacy_display and calendar_target from the policy file; the real calendar only refuses."""

    def policy(self, **kv):
        p = os.path.join(self.tmp, "policy.yaml")
        with open(p, "w") as fh:
            fh.write("".join("%s: %s\n" % (k, v) for k, v in kv.items()))
        return p

    def main(self, argv, env=None):
        out = io.StringIO()
        old = dict(os.environ)
        for k in ("LIFEOS_ALERT_TARGET", "GCAL_CALENDAR", "GCAL_CALENDAR_REAL"):
            os.environ.pop(k, None)
        os.environ.update(env or {})
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = gs.main(["--journal", self.journal, "--state-dir", self.state] + argv, service=self.svc)
        finally:
            os.environ.clear()
            os.environ.update(old)
        return code, out.getvalue()

    def test_target_test_uses_gcal_calendar(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        code, out = self.main(["--policy", self.policy(calendar_target="test")], {"GCAL_CALENDAR": CAL})
        self.assertEqual(code, 0, out)
        self.assertIn("pushed 1", out)

    def test_missing_target_key_means_test(self):
        self.assertEqual(gs.calendar_target(self.policy(privacy_display="busy")), "test")
        self.assertEqual(gs.calendar_target("/no/such/file"), "test")

    def test_target_real_without_an_id_refuses_and_changes_nothing(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        before = self.text()
        for env in ({}, {"GCAL_CALENDAR": CAL}, {"GCAL_CALENDAR": CAL, "GCAL_CALENDAR_REAL": ""}):
            for extra in ([], ["--dry-run"]):
                self.svc.calls.clear()
                code, out = self.main(["--policy", self.policy(calendar_target="real")] + extra, env)
                self.assertEqual(code, 4, out)
                self.assertIn("GCAL_CALENDAR_REAL is not set", out)
                self.assertEqual(self.svc.calls, [])        # no Google call
                self.assertEqual(self.text(), before)        # no journal line
        self.assertFalse(os.path.exists(os.path.join(self.state, "run.lock")))

    def test_target_real_with_an_id_uses_that_id(self):
        self.assertEqual(gs.resolve_calendar(self.policy(calendar_target="real"), {"GCAL_CALENDAR_REAL": "REAL-ID-PLACEHOLDER", "GCAL_CALENDAR": "t"}),
                         ("REAL-ID-PLACEHOLDER", ""))

    def test_unknown_target_refuses(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        code, out = self.main(["--policy", self.policy(calendar_target="prod")], {"GCAL_CALENDAR": CAL})
        self.assertEqual(code, 4, out)
        self.assertIn("unknown value", out)
        self.assertEqual(self.svc.calls, [])

    def test_calendar_option_still_overrides(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        code, out = self.main(["--calendar", CAL, "--policy", self.policy(calendar_target="real")])
        self.assertEqual(code, 0, out)

    def test_main_reads_privacy_display_from_the_policy_and_the_option_overrides(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written", detail="privacy=high"))
        code, out = self.main(["--policy", self.policy(privacy_display="full")], {"GCAL_CALENDAR": CAL})
        self.assertEqual(code, 0, out)
        self.assertIn("display full", out)
        self.assertEqual(self.svc.store["new1"]["summary"], N1)
        code, out = self.main(["--policy", self.policy(privacy_display="full"), "--privacy-display", "busy"], {"GCAL_CALENDAR": CAL})
        self.assertIn("display busy", out)
        self.assertEqual(self.svc.store["new1"]["summary"], "busy")

    def test_main_alerts_once_when_the_value_is_unreadable(self):
        self.write(jl(N1, "2026-10-28 07:00", "2026-10-28 08:00", "written"))
        code, out = self.main(["--policy", self.policy(privacy_display="nope")], {"GCAL_CALENDAR": CAL})
        self.assertIn("display busy", out)
        with open(os.path.join(self.state, "alerts.log")) as fh:
            self.assertEqual(fh.read().count("privacy_display unreadable, using busy"), 1)


if __name__ == "__main__":
    unittest.main()
