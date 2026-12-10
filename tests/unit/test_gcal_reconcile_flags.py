"""APR-0149: gcal_sync.py --reconcile-flags makes the free or busy flag of the events already in Google follow the rule a new entry
gets (APR-0146). Only the flag, only through the hidden key, dry run by default, counts only. No network, no Google libraries.
Run: python3 -B -m unittest discover -s tests/unit -p "test_gcal_reconcile_flags.py"
"""
import contextlib
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "gcal"))
sys.dont_write_bytecode = True

import gcal_busy as gb  # noqa: E402
import gcal_sync as gs  # noqa: E402
from test_gcal_sync import Base, CAL, jl  # noqa: E402

A = "CHO - test-call - 01192027-0001"
B = "CHO - test-trip - 01202027-0002"
C = "CHO - test-visit - 01212027-0003"
D = "CHO - test-lunch - 01222027-0004"
E = "CHO - test-walk - 01232027-0005"
F = "CHO - test-gone - 01242027-0006"


def times(day):
    return "2027-01-%02dT10:00:00-04:00" % day, "2027-01-%02dT11:00:00-04:00" % day


class Reconcile(Base):
    def entry(self, name, day, event, google, block=False, status="pushed"):
        """A written line (the CoS) and its pushed line (the push job): block=busy is only on the written line."""
        s, e = "2027-01-%02d 10:00" % day, "2027-01-%02d 11:00" % day
        out = jl(name, s, e, "written", event=event, detail="block=busy" if block else "")
        if status == "pushed":
            out += jl(name, s, e, "pushed", event=event, by="sync", detail="google=" + google)
        return out

    def keyed(self, gid, title, day, key, flag):
        s, e = times(day)
        extra = {"extendedProperties": {"private": {gb.KEY_FIELD: key}}}
        if flag:
            extra["transparency"] = flag
        self.svc.add(gid, title, s, e, **extra)

    def titled(self, gid, title, day, flag, hour_shift=0):
        s, e = times(day)
        if hour_shift:
            s = s.replace("T10:", "T%02d:" % (10 + hour_shift))
        extra = {"transparency": flag} if flag else {}
        self.svc.add(gid, title, s, e, **extra)

    def patches(self):
        return [c[1] for c in self.svc.calls if c[0] == "patch"]

    def other_writes(self):
        return [c for c in self.svc.calls if c[0] in ("insert", "delete")]

    def run_rc(self, dry_run=True, **kw):
        buf = io.StringIO()
        code, counts, changed = gs.reconcile_flags(self.svc, CAL, self.journal, "America/Puerto_Rico", dry_run,
                                                   out=lambda s: buf.write(s + "\n"), **kw)
        return code, counts, changed, buf.getvalue()

    def mixed(self):
        self.write(
            self.entry(A, 19, "ev-a", "ga"),                    # plain entry, Google opaque: to free
            self.entry(B, 20, "ev-b", "gb", block=True),        # block=busy, Google transparent: to busy
            self.entry(C, 21, "ev-c", "gc"),                    # plain, already transparent: right
            self.entry(D, 22, "ev-d", "gd", block=True),        # block=busy, already opaque: right (stays busy)
            self.entry(E, 23, "ev-e", "ge"),                    # key in Google is another one: refused
            self.entry(F, 24, "ev-f", "gf"),                    # not in Google any more
        )
        self.keyed("ga", "busy", 19, "ev-a", None)              # no field = opaque, as every old event
        self.keyed("gb", "busy", 20, "ev-b", "transparent")
        self.keyed("gc", "busy", 21, "ev-c", "transparent")
        self.keyed("gd", "busy", 22, "ev-d", "opaque")
        self.keyed("ge", "busy", 23, "ev-other", None)

    def test_dry_run_changes_nothing_and_counts_what_it_would_do(self):
        self.mixed()
        before_journal, before_store = self.text(), {k: dict(v) for k, v in self.svc.store.items()}
        code, counts, changed, out = self.run_rc(dry_run=True)
        self.assertEqual(code, 0)
        self.assertEqual(self.patches(), [])
        self.assertEqual(self.other_writes(), [])
        self.assertEqual(self.text(), before_journal)
        self.assertEqual(self.svc.store, before_store)
        self.assertEqual((counts["looked"], counts["right"], counts["to_free"], counts["to_busy"],
                          counts["key_mismatch"], counts["no_key"], counts["not_found"]), (6, 2, 1, 1, 1, 0, 1))
        self.assertIn("dry run, nothing changed", gs.reconcile_summary(counts, True))

    def test_apply_changes_only_the_flag_of_the_two_events(self):
        self.mixed()
        before_store = {k: dict(v) for k, v in self.svc.store.items()}
        code, counts, changed, out = self.run_rc(dry_run=False)
        self.assertEqual(sorted(changed), ["ga", "gb"])
        self.assertEqual(self.patches(), [{"eventId": "ga", "body": {"transparency": "transparent"}},
                                          {"eventId": "gb", "body": {"transparency": "opaque"}}])
        self.assertEqual(self.other_writes(), [])
        for gid, ev in self.svc.store.items():  # nothing but the flag differs
            old = before_store[gid]
            self.assertEqual({k: v for k, v in ev.items() if k != "transparency"}, {k: v for k, v in old.items() if k != "transparency"}, gid)
        self.assertEqual(self.svc.store["ga"]["transparency"], "transparent")
        self.assertEqual(self.svc.store["gb"]["transparency"], "opaque")
        self.assertEqual(self.svc.store["gd"]["transparency"], "opaque")  # block=busy stays busy
        self.assertEqual(self.svc.store["ge"].get("transparency", "opaque"), "opaque")  # the refused one is untouched

    def test_the_journal_only_gets_appended_pushed_lines_by_the_push_job(self):
        self.mixed()
        before = self.text()
        self.run_rc(dry_run=False)
        self.assertTrue(self.text().startswith(before))  # nothing edited
        new = self.new_lines(before)
        self.assertEqual(len(new), 2)
        for line in new:
            parts = [p.strip() for p in line.split("|")]
            self.assertEqual((parts[3], parts[6]), ("pushed", "sync"))
            self.assertIn("google=", parts[7])
        self.assertIn("flag=free", new[0])
        self.assertIn("flag=busy", new[1])

    def test_the_flag_follows_the_written_line_not_the_pushed_line(self):
        self.write(self.entry(B, 20, "ev-b", "gb", block=True))
        self.keyed("gb", "busy", 20, "ev-b", "transparent")
        code, counts, changed, out = self.run_rc(dry_run=False)
        self.assertEqual((counts["to_busy"], counts["to_free"]), (1, 0))
        self.assertEqual(self.svc.store["gb"]["transparency"], "opaque")

    def test_a_second_run_changes_nothing(self):
        self.mixed()
        self.run_rc(dry_run=False)
        n = len(self.patches())
        before = self.text()
        code, counts, changed, out = self.run_rc(dry_run=False)
        self.assertEqual((counts["to_free"], counts["to_busy"], changed), (0, 0, []))
        self.assertEqual(len(self.patches()), n)
        self.assertEqual(self.text(), before)

    def test_already_right_events_get_no_api_write(self):
        self.write(self.entry(C, 21, "ev-c", "gc"), self.entry(D, 22, "ev-d", "gd", block=True))
        self.keyed("gc", "busy", 21, "ev-c", "transparent")
        self.keyed("gd", "busy", 22, "ev-d", "opaque")
        code, counts, changed, out = self.run_rc(dry_run=False)
        self.assertEqual((counts["looked"], counts["right"]), (2, 2))
        self.assertEqual([c for c in self.svc.calls if c[0] in ("insert", "patch", "delete")], [])

    def test_a_key_mismatch_changes_nothing(self):
        self.write(self.entry(E, 23, "ev-e", "ge"))
        self.keyed("ge", "busy", 23, "ev-other", None)
        code, counts, changed, out = self.run_rc(dry_run=False)
        self.assertEqual((counts["key_mismatch"], counts["to_free"]), (1, 0))
        self.assertEqual(self.patches(), [])

    def test_an_event_without_the_key_is_only_counted(self):
        self.write(self.entry(A, 19, "ev-a", "ga"))
        self.titled("ga", A, 19, None)
        code, counts, changed, out = self.run_rc(dry_run=False)
        self.assertEqual((counts["no_key"], counts["to_free"]), (1, 0))
        self.assertEqual(self.patches(), [])
        self.assertIn("no key 1", gs.reconcile_summary(counts, False))

    def test_the_output_holds_counts_only(self):
        self.mixed()
        code, counts, changed, out = self.run_rc(dry_run=False)
        text = out + gs.reconcile_summary(counts, False)
        for secret in (A, B, C, D, E, F, "ga", "gb", "ev-a", "test-call"):
            self.assertNotIn(secret, text)

    def test_conflict_failed_and_deleted_entries_are_not_looked_at(self):
        s, e = "2027-01-19 10:00", "2027-01-19 11:00"
        self.write(jl(A, s, e, "written") + jl(A, s, e, "conflict", by="sync", detail="reason=x"),
                   self.entry(B, 20, "ev-b", "gb") + jl(B, "2027-01-20 10:00", "2027-01-20 11:00", "deleted", by="CoS"))
        self.keyed("gb", "busy", 20, "ev-b", None)
        code, counts, changed, out = self.run_rc(dry_run=False)
        self.assertEqual(counts["looked"], 0)
        self.assertEqual(self.patches(), [])

    def test_a_missing_journal_is_exit_4(self):
        code, counts, changed = gs.reconcile_flags(self.svc, CAL, os.path.join(self.tmp, "nope.md"), out=lambda s: None)
        self.assertEqual(code, 4)

    def test_every_run_of_the_entry_times_in_a_titled_event_is_left_alone_unless_the_option_is_on(self):
        self.write(self.entry(A, 19, "ev-a", "ga"))
        self.titled("ga", A, 19, None)
        code, counts, changed, out = self.run_rc(dry_run=False, include_titled=False)
        self.assertEqual(self.patches(), [])

    # ------------------------------------------------------------- the option include_titled (needs the CEO's word; off by default)

    def test_include_titled_changes_only_the_flag_of_an_exact_match(self):
        self.write(self.entry(A, 19, "ev-a", "ga"), self.entry(B, 20, "ev-b", "gb", block=True))
        self.titled("ga", A, 19, None)
        self.titled("gb", B, 20, "transparent")
        before = {k: dict(v) for k, v in self.svc.store.items()}
        code, counts, changed, out = self.run_rc(dry_run=False, include_titled=True)
        self.assertEqual((counts["to_free"], counts["to_busy"]), (1, 1))
        self.assertEqual([p["body"] for p in self.patches()], [{"transparency": "transparent"}, {"transparency": "opaque"}])
        for gid in ("ga", "gb"):
            self.assertEqual({k: v for k, v in self.svc.store[gid].items() if k != "transparency"},
                             {k: v for k, v in before[gid].items() if k != "transparency"})
        self.assertEqual(self.other_writes(), [])

    def test_include_titled_refuses_another_time_or_title_and_a_dry_run_changes_nothing(self):
        self.write(self.entry(A, 19, "ev-a", "ga"), self.entry(B, 20, "ev-b", "gb"))
        self.titled("ga", A, 19, None, hour_shift=2)            # another start time
        self.titled("gb", "CHO - test-other - 01202027-0009", 20, None)  # another title
        code, counts, changed, out = self.run_rc(dry_run=False, include_titled=True)
        self.assertEqual((counts["refused_other"], counts["to_free"]), (2, 0))
        self.assertEqual(self.patches(), [])
        self.write(self.entry(C, 21, "ev-c", "gc"))
        self.titled("gc", C, 21, None)
        code, counts, changed, out = self.run_rc(dry_run=True, include_titled=True)
        self.assertEqual((counts["to_free"], self.patches()), (1, []))


class ReconcileCommandLine(Base):
    def main(self, argv):
        out = io.StringIO()
        old = dict(os.environ)
        for k in ("LIFEOS_ALERT_TARGET", "GCAL_CALENDAR", "GCAL_CALENDAR_REAL"):
            os.environ.pop(k, None)
        try:
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
                code = gs.main(["--journal", self.journal, "--state-dir", self.state, "--calendar", CAL] + argv, service=self.svc)
        finally:
            os.environ.clear()
            os.environ.update(old)
        return code, out.getvalue()

    def setUp(self):
        super().setUp()
        self.write(jl(A, "2027-01-19 10:00", "2027-01-19 11:00", "written", event="ev-a") +
                   jl(A, "2027-01-19 10:00", "2027-01-19 11:00", "pushed", event="ev-a", by="sync", detail="google=ga"))
        s, e = times(19)
        self.svc.add("ga", "busy", s, e, extendedProperties={"private": {gb.KEY_FIELD: "ev-a"}})

    def test_the_dry_run_is_the_default(self):
        code, out = self.main(["--reconcile-flags"])
        self.assertEqual(code, 0)
        self.assertIn("dry run, nothing changed", out)
        self.assertEqual([c for c in self.svc.calls if c[0] in ("insert", "patch", "delete")], [])

    def test_apply_changes_and_writes_the_ids_file_and_prints_counts_only(self):
        ids = os.path.join(self.tmp, "ids.txt")
        code, out = self.main(["--reconcile-flags", "--apply", "--changed-ids-file", ids])
        self.assertEqual(code, 0)
        self.assertIn("applied", out)
        self.assertNotIn("ga", out.replace("changed", ""))  # no Google ID in the output
        self.assertNotIn(A, out)
        with open(ids) as fh:
            self.assertEqual(fh.read(), "ga\n")
        self.assertEqual(self.svc.store["ga"]["transparency"], "transparent")
        code, out = self.main(["--reconcile-flags", "--apply"])  # second run: nothing
        self.assertIn("free 0", out)
        self.assertEqual(len([c for c in self.svc.calls if c[0] == "patch"]), 1)

    def test_without_the_option_the_normal_push_runs(self):
        code, out = self.main([])
        self.assertIn("summary:", out)
        self.assertNotIn("reconcile flags", out)


if __name__ == "__main__":
    unittest.main()
