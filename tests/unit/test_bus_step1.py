"""Handover 56, Part 1 (APR-0162): install and rollback of bus step 1 on a scratch copy. Every test failed on the handover-55 scripts first."""
import hashlib, json, os, shutil, subprocess, tempfile, unittest


def _rd(p, mode="r"):
    with open(p, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f: return f.read()


def _wr(p, text, mode="w"):
    with open(p, mode, encoding="utf-8") as f: f.write(text)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STEP = os.path.join(ROOT, "deploy", "loop8", "bus-step1")
LEAVES = {"coo": "- Purchases (P-57, instruction set v1.10.14):", "cho": "- Purchases (P-57, instruction set v1.13):", "cfo": "- Purchases (P-57, instruction set v1.19):", "clo": "- Purchases (P-57, instruction set v1.5):"}


def sha(p):
    return hashlib.sha256(_rd(p, "rb")).hexdigest()


class Fix(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="bus-step1-")
        self.addCleanup(shutil.rmtree, self.d, True)
        d = self.d
        self.env = dict(os.environ, LOOP1_STATE=d + "/state", LOOP1_WORKSPACES=d + "/ws", LOOP1_BUS_DIR=d + "/bus", LOOP1_BACKUPS=d + "/bk", BUS_INSTALL_SCRATCH="1")
        os.makedirs(d + "/state"); os.makedirs(d + "/bus")
        cfg = {"plugins": {"entries": {"memory-core": {"enabled": True}}}, "gateway": {"port": 1}, "agents": {"entries": {a: {"tools": {"alsoAllow": ["read", "write"] if a != "coo" else ["read"]}} for a in ["coo", "cos", "cho", "cfo", "clo"]}}}
        _wr(d + "/state/openclaw.json", json.dumps(cfg, indent=1))
        for a in ["coo", "cos", "cho", "cfo", "clo"]:
            os.makedirs("%s/ws/%s" % (d, a))
            if a == "coo":
                shutil.copy(os.path.join(ROOT, "agent-files", "executive", "coo", "AGENTS.md"), d + "/ws/coo/AGENTS.md")
            else:
                body = "# %s\n\n- Domains (instruction set v1.0): who holds what.\n" % a
                if a in LEAVES: body += LEAVES[a] + " when the CEO tells you directly about a purchase, record it. Send a PURCHASE message to the COO.\n"
                body += "- Last rule (instruction set v1.0): stay short.\n"
                _wr(d + "/ws/%s/AGENTS.md" % a, body)

    def run_sh(self, name, *args):
        return subprocess.run(["bash", os.path.join(STEP, name)] + list(args), env=self.env, capture_output=True, text=True)

    def ws(self, a):
        return _rd("%s/ws/%s/AGENTS.md" % (self.d, a))

    def cfg(self):
        return json.loads(_rd(self.d + "/state/openclaw.json"))

    def snapshot(self):
        return {a: sha("%s/ws/%s/AGENTS.md" % (self.d, a)) for a in ["coo", "cos", "cho", "cfo", "clo"]}, sha(self.d + "/state/openclaw.json")

    def test_1_coo_send_call_rule_loses_only_the_purchase_sentences(self):
        before = [l for l in self.ws("coo").split("\n") if l.startswith("- Send call (P-62")][0]
        self.assertIn("PURCHASE", before)
        r = self.run_sh("bus-step1-install.sh"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        after = [l for l in self.ws("coo").split("\n") if l.startswith("- Send call (P-62")]
        self.assertEqual(len(after), 1); after = after[0]
        self.assertNotIn("PURCHASE", after); self.assertNotIn("purchase", after.lower())
        for keep in ("every sessions_send you make to another agent uses exactly these fields", "Never set watch.", "Do not look up the tool's API files", "The returned reply is the result."):
            self.assertIn(keep, after)
        self.assertTrue(after.startswith("- Send call (P-62, instruction set v1.10.17):"))

    def test_1_any_other_purchase_message_text_stops_the_install_and_names_the_rule(self):
        p = self.d + "/ws/cho/AGENTS.md"; _wr(p, "- Weekly summary (instruction set v1.0): send the COO a PURCHASE message each Friday.\n", "a")
        snap = self.snapshot(); r = self.run_sh("bus-step1-install.sh")
        self.assertNotEqual(r.returncode, 0); self.assertIn("Weekly summary", r.stdout); self.assertEqual(self.snapshot(), snap)

    def test_8_rollback_undoes_only_what_the_install_changed(self):
        orig = {a: self.ws(a) for a in ["coo", "cho", "cfo", "clo", "cos"]}
        r = self.run_sh("bus-step1-install.sh"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        # later changes by someone else: a new rule, another config key, another tool for an agent, a changed version of an unrelated rule
        _wr(self.d + "/ws/coo/AGENTS.md", "- A later rule (instruction set v9): added after the install.\n", "a")
        c = self.cfg(); c["gateway"]["port"] = 2; c["agents"]["entries"]["cho"]["tools"]["alsoAllow"].append("web_fetch"); _wr(self.d + "/state/openclaw.json", json.dumps(c, indent=1))
        t = self.ws("cfo").replace("Last rule (instruction set v1.0)", "Last rule (instruction set v1.1)"); _wr(self.d + "/ws/cfo/AGENTS.md", t)
        r = self.run_sh("bus-step1-rollback.sh"); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        c = self.cfg()
        self.assertNotIn("event-bus", c["plugins"]["entries"]); self.assertEqual(c["gateway"]["port"], 2)
        self.assertEqual(c["agents"]["entries"]["cho"]["tools"]["alsoAllow"], ["read", "write", "web_fetch"]); self.assertEqual(c["agents"]["entries"]["coo"]["tools"]["alsoAllow"], ["read"])
        self.assertEqual(self.ws("cho"), orig["cho"]); self.assertEqual(self.ws("clo"), orig["clo"]); self.assertEqual(self.ws("cos"), orig["cos"])
        self.assertEqual(self.ws("coo"), orig["coo"] + "- A later rule (instruction set v9): added after the install.\n")
        self.assertEqual(self.ws("cfo"), orig["cfo"].replace("Last rule (instruction set v1.0)", "Last rule (instruction set v1.1)"))
        self.assertFalse(os.path.exists(self.d + "/state/extensions/event-bus"))

    def test_8_rollback_stops_and_changes_nothing_when_an_installed_line_was_edited_later(self):
        self.run_sh("bus-step1-install.sh")
        p = self.d + "/ws/clo/AGENTS.md"; t = _rd(p).replace("Purchases on the bus", "Purchases on the bus (edited)"); _wr(p, t)
        snap = self.snapshot(); r = self.run_sh("bus-step1-rollback.sh")
        self.assertNotEqual(r.returncode, 0); self.assertIn("clo", r.stdout); self.assertEqual(self.snapshot(), snap); self.assertIn("event-bus", self.cfg()["plugins"]["entries"])

    def test_install_twice_says_already_and_changes_nothing(self):
        self.run_sh("bus-step1-install.sh"); snap = self.snapshot(); r = self.run_sh("bus-step1-install.sh")
        self.assertIn("already", r.stdout); self.assertEqual(self.snapshot(), snap)

    def test_dry_run_changes_nothing(self):
        snap = self.snapshot(); r = self.run_sh("bus-step1-install.sh", "--dry-run"); self.assertEqual(r.returncode, 0); self.assertEqual(self.snapshot(), snap)
        self.assertIn("Send call", r.stdout)


if __name__ == "__main__":
    unittest.main()
