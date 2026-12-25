"""Tests for the health-check line added in Loop 7 (APR-0125): file tools confined to the workspace.
The function is extracted with ast because health-check.py runs on import."""
import ast
import os
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HC = os.path.join(ROOT, "deploy", "loop1", "health-check.py")


def extract(path, names):
    with open(path) as fh:
        tree = ast.parse(fh.read())
    body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    ns = {}
    exec(compile(ast.Module(body=body, type_ignores=[]), path, "exec"), ns)
    return ns


status = extract(HC, {"workspace_confined_status"})["workspace_confined_status"]
coo_status = extract(HC, {"coo_tools_status"})["coo_tools_status"]
log_hits = extract(HC, {"log_policy_hits"})["log_policy_hits"]
topic_status = extract(HC, {"topic_index_status"})["topic_index_status"]


def tools(only="absent"):
    t = {"alsoAllow": ["read", "write", "edit"]}
    if only != "absent":
        t["fs"] = {"workspaceOnly": only}
    return t


def good():
    return {"cho": tools(True), "cos": tools(True), "cfo": tools(True)}


class ConfinedLine(unittest.TestCase):
    def test_all_confined_passes(self):
        self.assertEqual(status(good())[0], "PASS")

    def test_each_agent_false_fails(self):
        for a in ("cho", "cos", "cfo"):
            d = good()
            d[a] = tools(False)
            st, det = status(d)
            self.assertEqual(st, "FAIL", a)
            self.assertIn(a + ": workspaceOnly = False", det)

    def test_each_agent_missing_key_fails(self):
        for a in ("cho", "cos", "cfo"):
            d = good()
            d[a] = tools()
            self.assertEqual(status(d)[0], "FAIL", a)
            d[a] = {"alsoAllow": ["read"], "fs": {}}
            self.assertEqual(status(d)[0], "FAIL", a)

    def test_missing_tools_block_fails(self):
        d = good()
        d["cfo"] = None
        self.assertEqual(status(d)[0], "FAIL")

    def test_agent_without_file_tools_passes(self):
        d = good()
        d["cfo"] = {"alsoAllow": []}
        self.assertEqual(status(d)[0], "PASS")
        d["cfo"] = {}
        self.assertEqual(status(d)[0], "PASS")

    def test_coo_style_agent_without_tools_passes_even_when_false(self):
        self.assertEqual(status({"coo": {"fs": {"workspaceOnly": False}}})[0], "PASS")
        self.assertEqual(status({"coo": {}})[0], "PASS")

    def test_non_file_tool_in_also_allow_is_not_file_tools(self):
        d = good()
        d["cho"] = {"alsoAllow": ["sessions_send"], "fs": {"workspaceOnly": False}}
        self.assertEqual(status(d)[0], "PASS")


class CloKnown(unittest.TestCase):
    """Part 3 (APR-0127): the health check knows the CLO. Source-level checks, because the file runs on import."""
    with open(HC) as fh:
        src = fh.read()

    def test_clo_false_or_missing_fails(self):
        for bad in (tools(False), tools(), None):
            d = dict(good(), clo=bad)
            self.assertEqual(status(d)[0], "FAIL", bad)
        self.assertEqual(status(dict(good(), clo=tools(True)))[0], "PASS")

    def test_clo_is_in_every_list(self):
        for needle in ('AGENTS = ["coo", "cho", "cos", "cfo", "clo"]',
                       '"clo": ["coo", "cos"]}',
                       'for a in ("cho", "cos", "cfo", "clo")})',
                       'expected_slack = ["default", "cho", "cos", "cfo", "clo"]',
                       '("coo", "v1.10.17")',
                       '("cfo", "v1.19"), ("clo", "v1.7")',
                       '"clo": "department/clo"',
                       '"CLO": "lifestyle-clo"'):
            self.assertIn(needle, self.src)

    def test_cfo_is_expected_on_v111_not_v110(self):
        self.assertNotIn('("cfo", "v1.10")', self.src)


class CooReadOnly(unittest.TestCase):
    """APR-0137: the COO has exactly the read tool, confined to its workspace."""
    def test_pass_only_for_read_and_workspace_only(self):
        self.assertEqual(coo_status(["read"], {"workspaceOnly": True})[0], "PASS")
        self.assertEqual(coo_status([], {"workspaceOnly": True})[0], "FAIL")
        self.assertEqual(coo_status(["read"], {})[0], "FAIL")
        self.assertEqual(coo_status(["read"], {"workspaceOnly": False})[0], "FAIL")
        for extra in ("write", "edit", "apply_patch", "exec"):
            self.assertEqual(coo_status(["read", extra], {"workspaceOnly": True})[0], "FAIL")


class ToolsPolicyLogLine(unittest.TestCase):
    """APR-0138: the tools-policy log line about the COO is ignored; other agents still warn."""
    N = "tools policy: profile"

    @staticmethod
    def line(agent, escaped=True):
        q = '\\"' if escaped else '"'
        return ('{"0":"tools policy: profile %smessaging%s (agent %s%s%s) has configured tool sections"}'
                % (q, q, q, agent, q))

    def test_coo_line_gives_no_warn(self):
        for esc in (True, False):
            self.assertEqual(log_hits(self.N, [self.line("coo", esc)] * 5), 0)

    def test_other_agents_still_warn(self):
        for agent in ("cfo", "cho", "cos", "clo", "solo"):
            for esc in (True, False):
                self.assertEqual(log_hits(self.N, [self.line(agent, esc)]), 1, agent)

    def test_mixed_log_counts_only_the_other_agent(self):
        lines = [self.line("coo")] * 3 + [self.line("cfo")] * 2 + ["unrelated"]
        self.assertEqual(log_hits(self.N, lines), 2)

    def test_other_needles_unchanged(self):
        self.assertEqual(log_hits("memory] sync failed", ["a memory] sync failed b", "x"]), 1)


class TopicIndex(unittest.TestCase):
    """APR-0142: every state file has an index line; file names only."""
    def test_pass_when_every_file_is_named(self):
        self.assertEqual(topic_status(["budget.md", "topics.md"], "# h\n- budget | state/budget.md | x | d\n")[0], "PASS")
        self.assertEqual(topic_status(["topics.md"], "# h\n")[0], "PASS")

    def test_warn_when_a_file_has_no_line(self):
        st, det, miss = topic_status(["budget.md", "gifts.md", "topics.md"], "# h\n- budget | state/budget.md\n")
        self.assertEqual(st, "WARN")
        self.assertEqual(miss, ["gifts.md"])

    def test_warn_when_the_index_is_missing(self):
        self.assertEqual(topic_status(["budget.md"], None)[0], "WARN")

    def test_the_index_itself_is_not_required_to_name_itself(self):
        self.assertEqual(topic_status(["topics.md"], "")[0], "PASS")

    def test_loop8_commit_message_counts_as_an_instruction_commit(self):
        with open(HC) as fh:
            src = fh.read()
        self.assertIn('"Loop 8 topic rule" not in log', src)
        with open(os.path.join(ROOT, "deploy", "loop8", "loop8-topic-rule-upgrade.sh")) as fh:
            self.assertIn('"Loop 8 topic rule $(ver_new "$A") (APR-0142)"', fh.read())

    def test_loop8_domain_rule_commit_counts_as_an_instruction_commit(self):
        with open(HC) as fh:
            src = fh.read()
        self.assertIn('"Loop 8 domain rule" not in log', src)
        with open(os.path.join(ROOT, "deploy", "loop8", "loop8-domain-rule-upgrade.sh")) as fh:
            self.assertIn('"Loop 8 domain rule $(ver_new "$A") (APR-0144)"', fh.read())

    def test_loop8_nonblocking_commit_message_counts_and_the_cos_is_v111(self):
        with open(HC) as fh:
            src = fh.read()
        self.assertIn('"Loop 8 non-blocking" not in log', src)
        self.assertIn('("cos", "v1.11.2")', src)  # v1.11, the currency rule (APR-0147), the real-data rule (APR-0153)
        self.assertNotIn('("cos", "v1.10.2")', src)
        with open(os.path.join(ROOT, "deploy", "loop8", "loop8-nonblocking-upgrade.sh")) as fh:
            self.assertIn('"Loop 8 non-blocking rule v1.11 (APR-0146)"', fh.read())

    def test_loop8_currency_commit_message_counts_and_the_versions(self):
        with open(HC) as fh:
            src = fh.read()
        self.assertIn('"Loop 8 currency rule" not in log', src)
        with open(os.path.join(ROOT, "deploy", "loop8", "loop8-currency-rule-upgrade.sh")) as fh:
            self.assertIn('"Loop 8 currency rule $(ver_new "$A") (APR-0147)"', fh.read())

    def test_loop8_purchase_commit_message_counts_the_versions_and_no_doubled_v(self):
        with open(HC) as fh:
            src = fh.read()
        self.assertIn('"Loop 8 purchase rule" not in log', src)
        self.assertIn('("coo", "v1.10.17"), ("cos", "v1.11.2"), ("cho", "v1.15"), ("cfo", "v1.19"), ("clo", "v1.7")', src)
        self.assertIn('"instruction set vv" in open(', src)  # the doubled-v check (the slip of handover 45)
        self.assertIn("no doubled v in a version marker", src)
        with open(os.path.join(ROOT, "deploy", "loop8", "loop8-purchase-rule-upgrade.sh")) as fh:
            self.assertIn('"Loop 8 purchase rule v$V (APR-0148)"', fh.read())

    def test_version_lines_for_the_three_chiefs(self):
        with open(HC) as fh:
            src = fh.read()
        self.assertIn('("cho", "v1.15"), ("cfo", "v1.19"), ("clo", "v1.7")', src)
        self.assertIn('("coo", "v1.10.17")', src)


purchase_landing = extract(HC, {"purchase_landing_status"})["purchase_landing_status"]


class DefectFixHealthCheck(unittest.TestCase):
    """APR-0153: the defect-fix commit message counts, and the purchase landing check (part E): counts only."""

    TODAY = __import__("datetime").date(2026, 12, 10)

    def test_defect_fix_commit_message_counts(self):
        with open(HC) as fh:
            src = fh.read()
        self.assertIn('"Loop 8 defect fix" not in log', src)
        with open(os.path.join(ROOT, "deploy", "loop8", "loop8-defect-fix-upgrade.sh")) as fh:
            self.assertIn('"Loop 8 defect fix v$V (APR-0153)"', fh.read())

    def test_cfo_reply_commit_message_counts(self):
        with open(HC) as fh:
            self.assertIn('"Loop 8 CFO reply" not in log', fh.read())
        with open(os.path.join(ROOT, "deploy", "loop8", "loop8-cfo-reply-upgrade.sh")) as fh:
            self.assertIn('"Loop 8 CFO reply v1.17 (APR-0154)"', fh.read())

    def test_p60_commit_message_counts(self):
        with open(HC) as fh:
            self.assertIn('"Loop 8 P-60 wording" not in log', fh.read())
        with open(os.path.join(ROOT, "deploy", "loop8", "loop8-p60-upgrade.sh")) as fh:
            self.assertIn('"Loop 8 P-60 wording (APR-0155)"', fh.read())

    def test_coo_send_commit_message_counts(self):
        with open(HC) as fh:
            self.assertIn('"Loop 8 COO send call" not in log', fh.read())
        with open(os.path.join(ROOT, "deploy", "loop8", "loop8-coo-send-upgrade.sh")) as fh:
            self.assertIn('"Loop 8 COO send call v1.10.17 (APR-0157)"', fh.read())

    def test_cfo_paid_commit_message_counts(self):
        with open(HC) as fh:
            self.assertIn('"Loop 8 CFO paid per status" not in log', fh.read())
        with open(os.path.join(ROOT, "deploy", "loop8", "loop8-cfo-paid-upgrade.sh")) as fh:
            self.assertIn('"Loop 8 CFO paid per status v1.19 (APR-0156)"', fh.read())

    def sends(self, n, status="ok", pair="coo -> cfo", day="2026-12-10"):
        return ["%s 12:00 | send | %s | none | %s" % (day, pair, status) for _ in range(n)]

    def lines(self, n, day="2026-12-10"):
        return ["%s, test-x, planned, 5 DOP, owner CLO, run ID r, event ID e%d" % (day, i) for i in range(n)]

    def test_equal_counts_pass_and_show_both_numbers(self):
        st, detail = purchase_landing(self.sends(2), self.lines(2), self.TODAY)
        self.assertEqual(st, "PASS")
        self.assertIn(": 2;", detail)
        self.assertTrue(detail.endswith(": 2"))

    def test_a_sent_message_with_no_line_is_a_warn(self):
        st, detail = purchase_landing(self.sends(3), self.lines(2), self.TODAY)
        self.assertEqual(st, "WARN")
        self.assertIn(": 3;", detail)

    def test_more_lines_than_sends_passes_because_the_cfo_also_records_direct_entries(self):
        self.assertEqual(purchase_landing(self.sends(1), self.lines(4), self.TODAY)[0], "PASS")

    def test_nothing_sent_passes(self):
        self.assertEqual(purchase_landing([], [], self.TODAY)[0], "PASS")

    def test_only_ok_sends_from_the_coo_to_the_cfo_in_the_last_seven_days_count(self):
        sends = self.sends(1, status="error") + self.sends(1, pair="clo -> coo") + self.sends(1, day="2026-12-01") + self.sends(1)
        st, detail = purchase_landing(sends, self.lines(1), self.TODAY)
        self.assertEqual(st, "PASS")
        self.assertIn(": 1;", detail)
        st, _ = purchase_landing(self.sends(1, day="2026-12-04"), [], self.TODAY)
        self.assertEqual(st, "WARN")  # six days back is inside the window
        st, _ = purchase_landing(self.sends(1, day="2026-12-03"), [], self.TODAY)
        self.assertEqual(st, "PASS")  # seven days back is outside it

    def test_lines_without_an_event_id_or_old_lines_do_not_count(self):
        budget = ["2026-12-10, test-x, paid, 5 DOP, owner CLO", "2026-11-01, test-y, planned, 5 DOP, event ID e1"] + self.lines(1)
        st, detail = purchase_landing(self.sends(2), budget, self.TODAY)
        self.assertEqual(st, "WARN")
        self.assertTrue(detail.endswith(": 1"))

    def test_the_cfo_writes_the_event_id_in_more_than_one_form(self):
        budget = ["2026-12-10 | Purchase: test-x | planned | DOP 200 | owner: CLO | run: coo-20261210-0555 | event: coo-20261210-0555-coo-01",
                  "2026-12-10, test-y, planned, 150 DOP, owner CLO, run ID r, event ID loop48-s-a-clo-01",
                  "2026-12-10, test-z, paid, 40 DOP, owner CHO, run ID r, loop48-s-b-cho-01"]
        st, detail = purchase_landing(self.sends(3), budget, self.TODAY)
        self.assertEqual(st, "PASS")
        self.assertTrue(detail.endswith(": 3"))
        st, detail = purchase_landing(self.sends(1), ["2026-12-10, groceries, paid, 40 DOP, owner CHO"], self.TODAY)
        self.assertEqual(st, "WARN")  # a line with no event ID does not count

    def test_since_hides_older_days_but_not_newer_ones(self):
        import datetime
        since = datetime.date(2026, 12, 9)
        old = self.sends(2, day="2026-12-08")
        st, detail = purchase_landing(old, [], self.TODAY, since=since)
        self.assertEqual(st, "PASS")
        self.assertIn(": 0;", detail)
        st, _ = purchase_landing(old + self.sends(1, day="2026-12-09"), [], self.TODAY, since=since)
        self.assertEqual(st, "WARN")

    def test_nothing_from_a_line_is_printed(self):
        secret = "ZZ-SECRET-ITEM"
        budget = ["2026-12-10, %s, planned, 99 DOP, owner CLO, event ID e1" % secret]
        sends = ["2026-12-10 12:00 | send | coo -> cfo | run-%s | ok" % secret]
        st, detail = purchase_landing(sends, budget, self.TODAY)
        self.assertNotIn(secret, detail)
        self.assertNotIn("99", detail)

    def test_the_check_line_is_wired_into_the_report(self):
        with open(HC) as fh:
            src = fh.read()
        self.assertIn("purchase landing: sent PURCHASE messages have a CFO line", src)
        self.assertIn("purchase_landing_status(_sl, _bl,", src)
        self.assertIn("since=_dt.date(2026, 12, 11)", src)  # installed 2026-12-11: older days are not judged


if __name__ == "__main__":
    unittest.main()
