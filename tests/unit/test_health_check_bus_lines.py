"""Handover 56, Part 1 (APR-0162): the health check compares every bus line with its file (point 4) and, with the bus on, drops the purchase landing counter (point 7)."""
import ast, os, sqlite3, tempfile, unittest, shutil


def _rd(p, mode="r"):
    with open(p, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f: return f.read()


def _wr(p, text, mode="w"):
    with open(p, mode, encoding="utf-8") as f: f.write(text)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HC = os.path.join(ROOT, "deploy", "loop1", "health-check.py")


def extract(names):
    tree = ast.parse(_rd(HC))
    body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    ns = {"os": os}
    exec(compile(ast.Module(body=body, type_ignores=[]), HC, "exec"), ns)
    return ns


class Lines(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="hc-bus-"); self.addCleanup(shutil.rmtree, self.d, True)
        os.makedirs(self.d + "/ws/clo/state"); os.makedirs(self.d + "/ws/cfo/state")
        self.db = self.d + "/bus.sqlite"
        c = sqlite3.connect(self.db)
        c.executescript("create table events (id text primary key, state text); create table writes (event_id text, tag text, agent text, file text, line text, done integer);")
        for i, (agent, f) in enumerate((("clo", "lifestyle.md"), ("cfo", "budget.md"))):
            c.execute("insert into events values (?, 'done')", ("bus-%d" % i,)); c.execute("insert into writes values (?, '', ?, ?, ?, 1)", ("bus-%d" % i, agent, f, "line number %d | event: bus-%d" % (i, i)))
        c.commit(); c.close()

    def put(self, agent, f, text):
        _wr("%s/ws/%s/state/%s" % (self.d, agent, f), text)

    def test_4_all_lines_present_is_pass_and_a_missing_line_is_a_fail_without_content(self):
        fn = extract({"bus_lines_status"})["bus_lines_status"]
        self.put("clo", "lifestyle.md", "# x\nline number 0 | event: bus-0\n"); self.put("cfo", "budget.md", "# y\nline number 1 | event: bus-1\n")
        st, detail = fn(self.db, self.d + "/ws"); self.assertEqual(st, "PASS")
        self.put("clo", "lifestyle.md", "# x\n")
        st, detail = fn(self.db, self.d + "/ws"); self.assertEqual(st, "FAIL"); self.assertIn("1", detail); self.assertIn("bus-0", detail); self.assertNotIn("line number", detail)

    def test_4_a_doubled_line_is_a_fail_and_no_store_is_info(self):
        fn = extract({"bus_lines_status"})["bus_lines_status"]
        self.put("clo", "lifestyle.md", "line number 0 | event: bus-0\nline number 0 | event: bus-0\n"); self.put("cfo", "budget.md", "line number 1 | event: bus-1\n")
        self.assertEqual(fn(self.db, self.d + "/ws")[0], "FAIL"); self.assertEqual(fn(self.d + "/none.sqlite", self.d + "/ws")[0], "INFO")

    def test_7_the_landing_counter_is_dropped_when_the_bus_is_on(self):
        fn = extract({"landing_check_wanted"})["landing_check_wanted"]
        self.assertFalse(fn(True)); self.assertTrue(fn(False))
        src = _rd(HC); self.assertIn("landing_check_wanted(_bus_on)", src)


if __name__ == "__main__":
    unittest.main()
