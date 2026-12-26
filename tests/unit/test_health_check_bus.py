"""Tests for the bus store lines of the health check (APR-0158, handover 55). Functions are extracted with ast (health-check.py runs checks at import)."""
import ast
import os
import sqlite3
import tempfile
import unittest


def _rd(p, mode="r"):
    with open(p, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f: return f.read()


def _wr(p, text, mode="w"):
    with open(p, mode, encoding="utf-8") as f: f.write(text)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HC = os.path.join(ROOT, "deploy", "loop1", "health-check.py")


def extract(path, names):
    with open(path) as fh:
        tree = ast.parse(fh.read())
    body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    ns = {"os": os}
    exec(compile(ast.Module(body=body, type_ignores=[]), path, "exec"), ns)
    return ns


NS = extract(HC, {"bus_store_status", "bus_counts"})
STATUS, COUNTS = NS["bus_store_status"], NS["bus_counts"]
NOW = 1_800_000_000_000


def make(rows, notices):
    d = tempfile.mkdtemp(); p = os.path.join(d, "bus.sqlite"); c = sqlite3.connect(p)
    c.execute("create table events (id text, state text, ts integer)"); c.execute("create table notices (event_id text)")
    c.executemany("insert into events values (?,?,?)", rows); c.executemany("insert into notices values (?)", [(n,) for n in notices]); c.commit(); c.close()
    return p


class BusStore(unittest.TestCase):
    def test_absent_is_info(self):
        self.assertEqual(STATUS(COUNTS("/nonexistent/bus.sqlite", NOW))[0], "INFO")

    def test_healthy_is_pass(self):
        p = make([("a", "done", NOW - 1000), ("b", "failed", NOW - 1000)], ["b"])
        self.assertEqual(STATUS(COUNTS(p, NOW))[0], "PASS")

    def test_failed_without_notice_fails(self):
        p = make([("b", "failed", NOW - 1000)], [])
        self.assertEqual(STATUS(COUNTS(p, NOW))[0], "FAIL")

    def test_stuck_event_fails(self):
        p = make([("c", "delivered", NOW - 16 * 60 * 1000)], [])
        self.assertEqual(STATUS(COUNTS(p, NOW))[0], "FAIL")

    def test_recent_unfinished_is_fine(self):
        p = make([("c", "accepted", NOW - 60 * 1000)], [])
        self.assertEqual(STATUS(COUNTS(p, NOW))[0], "PASS")

    def test_damaged_file_fails(self):
        d = tempfile.mkdtemp(); p = os.path.join(d, "bus.sqlite"); _wr(p, "not a database at all")
        self.assertEqual(STATUS(COUNTS(p, NOW))[0], "FAIL")


if __name__ == "__main__":
    unittest.main()
