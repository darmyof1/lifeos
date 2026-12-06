"""P-56 (APR-0146): non-blocking entries by default, block=busy pushed opaque, all-day and multi-day entries, flag changes as moves.
No network, no Google libraries. Run: python3 -B -m unittest discover -s tests/unit -p "test_gcal_nonblocking.py"
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "scripts", "gcal"))
sys.dont_write_bytecode = True

import gcal_sync as gs  # noqa: E402
from test_gcal_sync import Base, jl  # noqa: E402

TRIP = "COO - test-trip - 01182027-0001"
CALL = "COO - test-call - 01192027-0001"
VISIT = "COO - test-visit - 01252027-0001"
HP = "CHO - test-checkup - 01192027-0002"


class NonBlockingPush(Base):
    def inserts(self):
        return [c[1]["body"] for c in self.svc.calls if c[0] == "insert"]

    def patches(self):
        return [c[1] for c in self.svc.calls if c[0] == "patch"]

    def test_a_plain_entry_builds_a_transparent_body(self):
        self.write(jl(CALL, "2027-01-19 10:00", "2027-01-19 11:00", "written"))
        self.go()
        (body,) = self.inserts()
        self.assertEqual(body["transparency"], "transparent")
        self.assertEqual(body["start"]["dateTime"], "2027-01-19T10:00:00-04:00")

    def test_block_busy_builds_an_opaque_body(self):
        self.write(jl(CALL, "2027-01-19 10:00", "2027-01-19 11:00", "written", detail="block=busy"))
        self.go()
        (body,) = self.inserts()
        self.assertEqual(body["transparency"], "opaque")

    def test_block_busy_next_to_other_details(self):
        e = gs.parse_journal(jl(CALL, "s", "e", "written", detail="privacy=high; block=busy"))[0]
        self.assertEqual(gs.block_flag(e), "opaque")
        e = gs.parse_journal(jl(CALL, "s", "e", "written", detail="privacy=high"))[0]
        self.assertEqual(gs.block_flag(e), "transparent")

    def test_midnight_to_midnight_is_an_all_day_event_with_the_end_day_excluded(self):
        self.write(jl(TRIP, "2027-01-18 00:00", "2027-01-19 00:00", "written"))
        self.go()
        (body,) = self.inserts()
        self.assertEqual(body["start"], {"date": "2027-01-18"})
        self.assertEqual(body["end"], {"date": "2027-01-19"})
        self.assertEqual(body["transparency"], "transparent")
        self.assertNotIn("dateTime", repr(body))

    def test_a_multi_day_all_day_entry_is_accepted(self):
        self.write(jl(TRIP, "2027-01-18 00:00", "2027-01-21 00:00", "written"))
        code, counts, _ = self.go()
        self.assertEqual((counts["pushed"], counts["conflict"]), (1, 0))
        (body,) = self.inserts()
        self.assertEqual((body["start"]["date"], body["end"]["date"]), ("2027-01-18", "2027-01-21"))

    def test_the_title_date_rule_still_applies_to_all_day_entries(self):
        self.write(jl(TRIP, "2027-01-19 00:00", "2027-01-21 00:00", "written"))
        code, counts, out = self.go()
        self.assertEqual((counts["pushed"], counts["conflict"]), (0, 1))
        self.assertIn("APR-0035", out)
        self.assertEqual(self.inserts(), [])

    def test_a_timed_entry_longer_than_a_day_is_still_refused(self):
        for start, end in (("2027-01-18 09:00", "2027-01-20 09:00"), ("2027-01-18 00:00", "2027-01-20 00:30"),
                           ("2027-01-18 08:00", "2027-01-21 00:00")):
            self.write(jl(TRIP, start, end, "written"))
            code, counts, out = self.go()
            self.assertEqual((counts["pushed"], counts["conflict"]), (0, 1), (start, end))
            self.assertIn("within one day", out)
        self.assertEqual(self.inserts(), [])

    def test_an_all_day_event_already_in_google_is_found_again(self):
        self.svc.add("t1", TRIP, None, None, all_day=("2027-01-18", "2027-01-21"))
        self.write(jl(TRIP, "2027-01-18 00:00", "2027-01-21 00:00", "written"))
        code, counts, out = self.go()
        self.assertIn("already in Google", out)
        self.assertEqual(self.svc.writes(), [])

    def test_an_existing_event_keeps_its_flag_without_a_flag_change(self):
        self.svc.add("c1", CALL, "2027-01-19T10:00:00-04:00", "2027-01-19T11:00:00-04:00")  # opaque, as every old event
        self.write(jl(CALL, "2027-01-19 10:00", "2027-01-19 11:00", "written"))
        code, counts, out = self.go()
        self.assertIn("already in Google", out)
        self.assertEqual(self.svc.writes(), [])
        self.assertNotIn("transparency", self.svc.store["c1"])

    def test_a_move_from_non_blocking_to_blocking_and_back_updates_the_flag(self):
        self.svc.add("v1", VISIT, "2027-01-25T15:00:00-04:00", "2027-01-25T16:00:00-04:00", transparency="transparent")
        T = ("2027-01-25 15:00", "2027-01-25 16:00")
        self.write(jl(VISIT, *T, "pushed", by="sync", detail="google=v1"),
                   jl(VISIT, *T, "moved", run="r2", event="r2-coo-01"),
                   jl(VISIT, *T, "written", run="r2", event="r2-coo-01", detail="block=busy"))
        code, counts, out = self.go()
        self.assertEqual((counts["pushed"], counts["conflict"]), (1, 0), out)
        self.assertIn("flag updated", out)
        self.assertEqual(self.svc.store["v1"]["transparency"], "opaque")
        self.assertEqual([sorted(p["body"]) for p in self.patches()], [["transparency"]])  # times were the same: only the flag
        before = self.text()
        with open(self.journal, "a") as fh:
            fh.write(jl(VISIT, *T, "moved", run="r3", event="r3-coo-01", detail="block=busy"))
            fh.write(jl(VISIT, *T, "written", run="r3", event="r3-coo-01"))
        code, counts, out = self.go()
        self.assertEqual((counts["pushed"], counts["conflict"]), (1, 0), out)
        self.assertEqual(self.svc.store["v1"]["transparency"], "transparent")

    def test_the_flag_change_is_found_even_if_the_moved_line_has_no_detail(self):
        self.svc.add("v1", VISIT, "2027-01-25T15:00:00-04:00", "2027-01-25T16:00:00-04:00", transparency="opaque")
        T = ("2027-01-25 15:00", "2027-01-25 16:00")
        self.write(jl(VISIT, *T, "written", detail="block=busy"),
                   jl(VISIT, *T, "pushed", by="sync", detail="google=v1"),
                   jl(VISIT, *T, "moved", run="r2", event="r2-coo-01"),
                   jl(VISIT, *T, "written", run="r2", event="r2-coo-01"))
        code, counts, out = self.go()
        self.assertEqual(self.svc.store["v1"]["transparency"], "transparent")

    def test_a_move_with_new_times_and_a_new_flag_changes_both(self):
        self.svc.add("v1", VISIT, "2027-01-25T15:00:00-04:00", "2027-01-25T16:00:00-04:00", transparency="transparent")
        self.write(jl(VISIT, "2027-01-25 15:00", "2027-01-25 16:00", "pushed", by="sync", detail="google=v1"),
                   jl(VISIT, "2027-01-25 15:00", "2027-01-25 16:00", "moved", run="r2", event="r2-coo-01"),
                   jl(VISIT, "2027-01-25 16:00", "2027-01-25 17:00", "written", run="r2", event="r2-coo-01", detail="block=busy"))
        self.go()
        ev = self.svc.store["v1"]
        self.assertEqual((ev["transparency"], ev["start"]["dateTime"]), ("opaque", "2027-01-25T16:00:00-04:00"))

    def test_a_plain_move_leaves_an_old_events_flag_alone(self):
        self.svc.add("v1", VISIT, "2027-01-25T15:00:00-04:00", "2027-01-25T16:00:00-04:00")  # old event: opaque, no field
        self.write(jl(VISIT, "2027-01-25 15:00", "2027-01-25 16:00", "pushed", by="sync", detail="google=v1"),
                   jl(VISIT, "2027-01-25 15:00", "2027-01-25 16:00", "moved", run="r2", event="r2-coo-01"),
                   jl(VISIT, "2027-01-25 16:00", "2027-01-25 17:00", "written", run="r2", event="r2-coo-01"))
        self.go()
        self.assertNotIn("transparency", self.svc.store["v1"])
        self.assertEqual(self.svc.store["v1"]["start"]["dateTime"], "2027-01-25T16:00:00-04:00")

    def test_switching_between_timed_and_all_day_is_a_conflict(self):
        self.svc.add("v1", VISIT, "2027-01-25T15:00:00-04:00", "2027-01-25T16:00:00-04:00")
        self.write(jl(VISIT, "2027-01-25 15:00", "2027-01-25 16:00", "pushed", by="sync", detail="google=v1"),
                   jl(VISIT, "2027-01-25 15:00", "2027-01-25 16:00", "moved", run="r2", event="r2-coo-01"),
                   jl(VISIT, "2027-01-25 00:00", "2027-01-26 00:00", "written", run="r2", event="r2-coo-01"))
        code, counts, out = self.go()
        self.assertEqual(counts["conflict"], 1)
        self.assertEqual(self.svc.writes(), [])

    def test_a_multi_day_entry_moves_as_all_day_dates(self):
        self.svc.add("t1", TRIP, None, None, all_day=("2027-01-18", "2027-01-21"), transparency="transparent")
        self.write(jl(TRIP, "2027-01-18 00:00", "2027-01-21 00:00", "pushed", by="sync", detail="google=t1"),
                   jl(TRIP, "2027-01-18 00:00", "2027-01-21 00:00", "moved", run="r2", event="r2-coo-01"),
                   jl(TRIP, "2027-01-18 00:00", "2027-01-22 00:00", "written", run="r2", event="r2-coo-01"))
        code, counts, out = self.go()
        self.assertEqual((counts["pushed"], counts["conflict"]), (1, 0), out)
        self.assertEqual(self.svc.store["t1"]["end"], {"date": "2027-01-22"})

    def test_privacy_display_is_unchanged_and_the_flag_follows_block_busy(self):
        self.write(jl(HP, "2027-01-19 09:00", "2027-01-19 10:00", "written", detail="privacy=high"),
                   jl("CHO - test-other - 01192027-0003", "2027-01-19 12:00", "2027-01-19 13:00", "written", event="r1-cho-03",
                      detail="privacy=high; block=busy"))
        self.go()
        a, b = self.inserts()
        self.assertEqual((a["summary"], a["transparency"]), ("busy", "transparent"))
        self.assertEqual((b["summary"], b["transparency"]), ("busy", "opaque"))
        self.assertNotIn("test-checkup", repr(self.svc.calls))
        self.assertNotIn("test-other", repr(self.svc.calls))

    def test_a_privacy_entry_cannot_be_all_day_yet(self):
        self.write(jl(HP, "2027-01-19 00:00", "2027-01-20 00:00", "written", detail="privacy=high"))
        code, counts, out = self.go()
        self.assertEqual((counts["conflict"], counts["pushed"]), (1, 0))
        self.assertEqual(self.inserts(), [])

    def test_a_flag_change_on_a_privacy_entry_updates_the_busy_event(self):
        self.svc.add("b1", "busy", "2027-01-19T09:00:00-04:00", "2027-01-19T10:00:00-04:00", transparency="transparent",
                     extendedProperties={"private": {"lifeos_event": "r2-cho-02"}})
        T = ("2027-01-19 09:00", "2027-01-19 10:00")
        self.write(jl(HP, *T, "pushed", by="sync", detail="google=b1; privacy=high"),
                   jl(HP, *T, "moved", run="r2", event="r2-cho-02", detail="privacy=high"),
                   jl(HP, *T, "written", run="r2", event="r2-cho-02", detail="privacy=high; block=busy"))
        code, counts, out = self.go()
        self.assertEqual((counts["pushed"], counts["conflict"]), (1, 0), out)
        self.assertEqual(self.svc.store["b1"]["transparency"], "opaque")
        self.assertEqual(self.svc.store["b1"]["summary"], "busy")


class DryRunAndDeleteGate(Base):
    def test_dry_run_prints_flag_and_dates_and_no_title_for_privacy_entries(self):
        self.write(jl(TRIP, "2027-01-18 00:00", "2027-01-21 00:00", "written"),
                   jl(CALL, "2027-01-19 10:00", "2027-01-19 11:00", "written", event="r1-coo-02", detail="block=busy"),
                   jl(HP, "2027-01-19 09:00", "2027-01-19 10:00", "written", event="r1-cho-03", detail="privacy=high"))
        before = self.text()
        code, counts, out = self.go(dry_run=True)
        self.assertEqual(self.text(), before)
        self.assertEqual(self.svc.writes(), [])
        self.assertIn("flag=free all-day start=2027-01-18 end=2027-01-21", out)
        self.assertIn("flag=busy timed start=2027-01-19T10:00 end=2027-01-19T11:00", out)
        self.assertIn("flag=free timed start=2027-01-19T09:00 end=2027-01-19T10:00", out)
        self.assertNotIn("test-checkup", out)
        self.assertIn(TRIP, out)  # a normal entry is named

    def test_the_delete_gate_is_unchanged(self):
        self.svc.add("c1", CALL, "2027-01-19T10:00:00-04:00", "2027-01-19T11:00:00-04:00", transparency="transparent")
        self.write(jl(CALL, "2027-01-19 10:00", "2027-01-19 11:00", "pushed", by="sync", detail="google=c1"),
                   jl(CALL, "2027-01-19 10:00", "2027-01-19 11:00", "deleted", run="r3", event="r3-coo-01"))
        code, counts, out = self.go()  # no --allow-deletes
        self.assertIn("--allow-deletes is not set", out)
        self.assertIn("c1", self.svc.store)
        code, counts, out = self.go(allow_deletes=True)  # no delete-pending-approval line
        self.assertIn("no delete-pending-approval", out)
        self.assertIn("c1", self.svc.store)
        self.assertEqual([c for c in self.svc.calls if c[0] == "delete"], [])

    def test_the_job_never_edits_a_journal_line(self):
        self.write(jl(TRIP, "2027-01-18 00:00", "2027-01-21 00:00", "written"))
        before = self.text()
        self.go()
        self.assertTrue(self.text().startswith(before))


if __name__ == "__main__":
    unittest.main()
