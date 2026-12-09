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
                       '("coo", "v1.10.14")',
                       '("cfo", "v1.15"), ("clo", "v1.5")',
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
        self.assertIn('("cos", "v1.11.1")', src)  # v1.11 plus the currency rule (APR-0147)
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
        self.assertIn('("coo", "v1.10.14"), ("cos", "v1.11.1"), ("cho", "v1.13"), ("cfo", "v1.15"), ("clo", "v1.5")', src)
        self.assertIn('"instruction set vv" in open(', src)  # the doubled-v check (the slip of handover 45)
        self.assertIn("no doubled v in a version marker", src)
        with open(os.path.join(ROOT, "deploy", "loop8", "loop8-purchase-rule-upgrade.sh")) as fh:
            self.assertIn('"Loop 8 purchase rule v$V (APR-0148)"', fh.read())

    def test_version_lines_for_the_three_chiefs(self):
        with open(HC) as fh:
            src = fh.read()
        self.assertIn('("cho", "v1.13"), ("cfo", "v1.15"), ("clo", "v1.5")', src)
        self.assertIn('("coo", "v1.10.14")', src)


if __name__ == "__main__":
    unittest.main()
