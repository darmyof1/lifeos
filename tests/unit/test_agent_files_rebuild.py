"""Rebuild the five agents' instruction files from the repo scripts in a temporary HOME (placeholder channel IDs, a stub pgrep)
and check that every file under agent-files/ is byte for byte what the scripts produce (APR-0097, APR-0098)."""
import os
import shutil
import subprocess
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEPLOY = os.path.join(ROOT, "deploy", "loop1")
SCRIPTS = ["loop1-agent-files.sh", "loop1-v13-upgrade.sh", "loop1-v14-upgrade.sh", "loop1-v15-upgrade.sh",
           "loop1-v16-upgrade.sh", "loop1-v17-upgrade.sh", "loop1-v18-upgrade.sh", "loop1-v19-upgrade.sh",
           "loop1-v191-upgrade.sh", "loop1-v110-upgrade.sh", "loop1-v1101-upgrade.sh", "loop1-v1102-upgrade.sh",
           "loop1-v1103-upgrade.sh", "loop1-v1104-upgrade.sh", "loop1-v1105-upgrade.sh", "loop1-v1106-upgrade.sh", "loop1-v1107-upgrade.sh",
           "loop1-v111-upgrade.sh", "loop7-clo-agent-files.sh", "loop1-v1108-upgrade.sh", "loop1-v11-clo-upgrade.sh", "loop1-v1109-upgrade.sh", "loop1-v11010-upgrade.sh", "loop1-v11011-upgrade.sh", "loop1-v11012-upgrade.sh", "../loop8/loop8-topic-rule-upgrade.sh", "../loop8/loop8-domain-rule-upgrade.sh", "../loop8/loop8-nonblocking-upgrade.sh", "../loop8/loop8-currency-rule-upgrade.sh", "../loop8/loop8-purchase-rule-upgrade.sh", "../loop8/loop8-defect-fix-upgrade.sh", "../loop8/loop8-cfo-reply-upgrade.sh", "../loop8/loop8-p60-upgrade.sh", "../loop8/loop8-cfo-paid-upgrade.sh", "../loop8/loop8-coo-send-upgrade.sh"]
PATHS = {"coo": "executive/coo", "cos": "executive/cos", "cho": "department/cho", "cfo": "department/cfo", "clo": "department/clo"}
FILES = ("AGENTS.md", "SOUL.md", "IDENTITY.md", "USER.md")
ENV = "staff-cos={{COS_CHANNEL_ID}}\noperations-coo={{COO_CHANNEL_ID}}\nhealth-cho={{CHO_CHANNEL_ID}}\nfinance-cfo={{CFO_CHANNEL_ID}}\nlifestyle-clo={{CLO_CHANNEL_ID}}\n"


@unittest.skipUnless(shutil.which("bash") and shutil.which("git"), "needs bash and git")
class AgentFilesRebuild(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.home = os.path.join(cls.tmp, "home")
        cls.w = os.path.join(cls.home, "loop1", "workspaces")
        cls.bin = os.path.join(cls.tmp, "bin")
        os.makedirs(cls.bin)
        with open(os.path.join(cls.bin, "pgrep"), "w") as fh:
            fh.write("#!/bin/sh\nexit 1\n")
        os.chmod(os.path.join(cls.bin, "pgrep"), 0o755)
        for a in PATHS:
            os.makedirs(os.path.join(cls.w, a))
            subprocess.run(["git", "init", "-q"], cwd=os.path.join(cls.w, a), check=True)
        with open(os.path.join(cls.home, "loop1", "slack-channels.env"), "w") as fh:
            fh.write(ENV)
        env = dict(os.environ, HOME=cls.home, PATH=cls.bin + os.pathsep + os.environ["PATH"])
        cls.failed = []
        for s in SCRIPTS:
            r = subprocess.run(["bash", os.path.normpath(os.path.join(DEPLOY, s))], env=env, capture_output=True, text=True)
            if r.returncode != 0:
                cls.failed.append((s, (r.stdout + r.stderr)[-300:]))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_every_script_runs(self):
        self.assertEqual(self.failed, [])

    def test_repo_copies_match_the_rebuild(self):
        for a, d in PATHS.items():
            for f in FILES:
                with self.subTest(file="%s/%s" % (d, f)):
                    with open(os.path.join(ROOT, "agent-files", d, f), "rb") as fh:
                        repo = fh.read()
                    with open(os.path.join(self.w, a, f), "rb") as fh:
                        built = fh.read()
                    self.assertTrue(repo, "repo copy is empty")
                    self.assertEqual(repo, built)

    def test_clo_workspace_is_its_own_repo_with_the_state_header_and_a_version(self):
        clo = os.path.join(self.w, "clo")
        with open(os.path.join(clo, "AGENTS.md")) as fh:
            self.assertIn("instruction set v1.0", fh.read())
        with open(os.path.join(clo, "state", "lifestyle.md")) as fh:
            self.assertEqual(len(fh.read().strip().splitlines()), 1)
        r = subprocess.run(["git", "-C", clo, "log", "--oneline"], capture_output=True, text=True)
        self.assertEqual(len(r.stdout.strip().splitlines()), 8)  # P-60 wording (APR-0155) is the 8th; created at v1.0, v1.1 (APR-0128), topic rule v1.2 (APR-0142), domain rule v1.3 (APR-0144), currency rule v1.4 (APR-0147), purchase rule v1.5 (APR-0148), defect fix v1.6 (APR-0153)

    def test_cfo_is_on_v111_and_may_send_to_the_cos(self):
        with open(os.path.join(self.w, "cfo", "AGENTS.md")) as fh:
            t = fh.read()
        self.assertIn("instruction set v1.11", t)
        self.assertIn("COO and CoS. (ADR-0018, APR-0092)", t)
        self.assertEqual(t.count("\nCOO. (ADR-0018)\n"), 0)
        self.assertEqual(t.count("## Investments"), 1)

    def test_v111_second_run_changes_nothing_and_v110_is_required(self):
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        path = os.path.join(self.w, "cfo", "AGENTS.md")
        with open(path, "rb") as fh:
            before = fh.read()
        r = subprocess.run(["bash", os.path.join(DEPLOY, "loop1-v111-upgrade.sh")], env=env, capture_output=True, text=True)
        self.assertIn("already v1.11", r.stdout)
        with open(path, "rb") as fh:
            self.assertEqual(fh.read(), before)
        old = os.path.join(self.tmp, "old")
        os.makedirs(os.path.join(old, "cfo"))
        with open(os.path.join(old, "cfo", "AGENTS.md"), "w") as fh:
            fh.write("COO. (ADR-0018)\ninstruction set v1.9\n")
        r = subprocess.run(["bash", os.path.join(DEPLOY, "loop1-v111-upgrade.sh")], env=dict(env, LOOP1_WORKSPACES=old),
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not on v1.10", r.stdout)


    def test_coo_v1108_and_clo_v11_routing(self):
        with open(os.path.join(self.w, "coo", "AGENTS.md")) as fh:
            coo = fh.read()
        self.assertIn("instruction set v1.10.8", coo)
        self.assertIn("\nCHO, CoS, CFO, CLO. (ADR-0018)\n", coo)
        self.assertEqual(coo.count("| CLO |"), 1)
        self.assertIn("sessionKey agent:clo:main", coo)
        self.assertIn("never to the CHO", coo)
        with open(os.path.join(self.w, "clo", "AGENTS.md")) as fh:
            clo = fh.read()
        self.assertIn("APR-0128, instruction set v1.1)", clo)
        self.assertIn("sessionKey agent:cos:main", clo)
        self.assertIn("ask him for the date", clo)
        self.assertIn("from memory and may be wrong", clo)
        self.assertEqual(clo.count("premiere night, or"), 1)

    def test_coo_v1109_run_id_rule(self):
        with open(os.path.join(self.w, "coo", "AGENTS.md")) as fh:
            coo = fh.read()
        self.assertEqual(coo.count("instruction set v1.10.9"), 1)
        self.assertIn("coo-<YYYYMMDD>-<HHMM>", coo)
        self.assertIn("Never use a word, name or code from the CEO's messages", coo)
        self.assertEqual([l for l in coo.split("\n") if l.startswith("- Run IDs (instruction set v1.10.9)")].__len__(), 1)

    def test_coo_v11012_replaces_the_status_rule(self):
        with open(os.path.join(self.w, "coo", "AGENTS.md")) as fh:
            coo = fh.read()
        self.assertEqual(coo.count("- Status questions ("), 1)
        self.assertEqual(coo.count("instruction set v1.10.12"), 1)
        self.assertNotIn("(instruction set v1.10.11): you cannot see", coo)
        self.assertNotIn("(instruction set v1.10.10): you cannot see", coo)
        self.assertIn("read the last entries in your own state files", coo)
        self.assertIn("send-log-YYYY-MM.md", coo)
        self.assertIn("changed while starting work", coo)
        self.assertIn("Never write a file path or a file name", coo)
        self.assertTrue(coo.rstrip("\n").split("\n")[-5].startswith("- Status questions (instruction set v1.10.12)"))  # the currency, purchase, send call (APR-0157) and test-items rules follow it

    def test_v1108_and_v11_second_run_change_nothing_and_need_the_previous_version(self):
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        for script, agent, word in (("loop1-v1108-upgrade.sh", "coo", "already v1.10.8"), ("loop1-v11-clo-upgrade.sh", "clo", "already v1.1"), ("loop1-v1109-upgrade.sh", "coo", "already v1.10.9"), ("loop1-v11010-upgrade.sh", "coo", "already v1.10.10"), ("loop1-v11011-upgrade.sh", "coo", "already v1.10.11"), ("loop1-v11012-upgrade.sh", "coo", "already v1.10.12")):
            path = os.path.join(self.w, agent, "AGENTS.md")
            with open(path, "rb") as fh:
                before = fh.read()
            r = subprocess.run(["bash", os.path.join(DEPLOY, script)], env=env, capture_output=True, text=True)
            self.assertIn(word, r.stdout)
            with open(path, "rb") as fh:
                self.assertEqual(fh.read(), before)
            old = os.path.join(self.tmp, "old-" + script)
            os.makedirs(os.path.join(old, agent))
            with open(os.path.join(old, agent, "AGENTS.md"), "w") as fh:
                fh.write("instruction set v1.2\n")
            r = subprocess.run(["bash", os.path.join(DEPLOY, script)], env=dict(env, LOOP1_WORKSPACES=old), capture_output=True, text=True)
            self.assertNotEqual(r.returncode, 0)

    def test_topic_rule_once_per_chief_and_index_names_only(self):
        for a, ver in (("cho", "v1.10"), ("cfo", "v1.12"), ("clo", "v1.2")):
            with self.subTest(agent=a):
                with open(os.path.join(self.w, a, "AGENTS.md")) as fh:
                    t = fh.read()
                self.assertEqual(t.count("- New topics (instruction set"), 1)
                self.assertEqual(t.count("- New topics (instruction set %s):" % ver), 1)
                self.assertTrue(t.rstrip("\n").split("\n")[-5].startswith("- New topics (instruction set %s)" % ver))  # domain, currency, purchase and test-items rules follow it
                self.assertIn("state/topics.md", t)
                self.assertIn("Never ask for or write passwords, account numbers or login details.", t)
                self.assertIn("say which chief holds that domain and write nothing", t)
                self.assertNotIn("<version>", t)
                topics = os.path.join(self.w, a, "state", "topics.md")
                self.assertTrue(os.path.exists(topics))
        for a in ("coo", "cos"):
            with open(os.path.join(self.w, a, "AGENTS.md")) as fh:
                self.assertNotIn("New topics", fh.read())
        with open(os.path.join(self.w, "clo", "AGENTS.md")) as fh:
            clo = fh.read()
        self.assertIn("such as the TV shows he follows, travel, hobbies, home projects and vehicle maintenance", clo)
        self.assertNotIn("starting with the TV shows he follows", clo)

    def test_domain_rule_exactly_once_per_chief_and_the_cfo_savings_sentence(self):
        with open(os.path.join(ROOT, "deploy", "loop8", "domain-rule-approved.md")) as fh:
            approved = fh.read()
        part_a = [l for l in approved.split("\n") if l.startswith('"- Domains (instruction set <version>)')][0].strip('"')
        part_b = [l for l in approved.split("\n") if l.startswith('"Money the CEO sets aside')][0].strip('"')
        for a, ver in (("cho", "v1.11"), ("cfo", "v1.13"), ("clo", "v1.3")):
            with self.subTest(agent=a):
                with open(os.path.join(self.w, a, "AGENTS.md")) as fh:
                    t = fh.read()
                self.assertEqual(t.count("Domains (instruction set"), 1)
                self.assertEqual(t.count("- Domains (instruction set %s): who holds what." % ver), 1)
                last = t.rstrip("\n").split("\n")[-4]  # the currency, purchase and test-items rules (APR-0147, APR-0148, APR-0153) follow it
                want = part_a.replace("<version>", ver) + ((" " + part_b) if a == "cfo" else "")
                self.assertEqual(last, want)
                self.assertEqual(t.count("Money the CEO sets aside"), 1 if a == "cfo" else 0)
                self.assertNotIn("<version>", t)
                self.assertEqual(t.count("- New topics (instruction set"), 1)
        for a in ("coo", "cos"):
            with open(os.path.join(self.w, a, "AGENTS.md")) as fh:
                self.assertNotIn("Domains (instruction set", fh.read())

    def test_nonblocking_one_new_rule_one_changed_sentence_cos_only(self):
        import re
        with open(os.path.join(ROOT, "deploy", "loop8", "p56-nonblocking-approved.md")) as fh:
            approved = fh.read()
        rule = re.search(r'^"(- Non-blocking by default \(P-56, instruction set v1\.11\):.*)"$', approved, re.M).group(1)
        with open(os.path.join(self.w, "cos", "AGENTS.md")) as fh:
            t = fh.read()
        self.assertEqual(t.count("Non-blocking by default (P-56"), 1)
        self.assertEqual(t.rstrip("\n").split("\n")[-2], rule)  # the CoS: the currency rule (APR-0147) is last
        self.assertEqual(t.count("check the journal for an entry that carries block=busy in its detail column and overlaps it in time on the same day"), 1)
        self.assertEqual(t.count("check the journal for an entry that overlaps it in time on the same day"), 0)
        self.assertEqual(t.count("- Overlaps (S-08, APR-0092, instruction set v1.10)"), 1)  # the rule keeps its own marker
        self.assertEqual(t.count("instruction set v1.11)"), 1)  # v1.11.1 (currency rule, APR-0147) is a different marker
        others = []
        for a in ("coo", "cho", "cfo", "clo"):
            with open(os.path.join(self.w, a, "AGENTS.md")) as fh:
                others.append(fh.read())
        self.assertNotIn("Non-blocking by default", "".join(others))
        r = subprocess.run(["git", "-C", os.path.join(self.w, "cos"), "log", "--pretty=%s"], capture_output=True, text=True)
        self.assertIn("Loop 8 non-blocking rule v1.11 (APR-0146)", r.stdout.splitlines())  # the currency commit (APR-0147) follows it

    def test_nonblocking_upgrade_second_run_old_version_and_half_applied(self):
        script = os.path.join(ROOT, "deploy", "loop8", "loop8-nonblocking-upgrade.sh")
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        path = os.path.join(self.w, "cos", "AGENTS.md")
        with open(path, "rb") as fh:
            before = fh.read()
        r = subprocess.run(["bash", script], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("already has the non-blocking rule", r.stdout)
        with open(path, "rb") as fh:
            self.assertEqual(fh.read(), before)
        old = os.path.join(self.tmp, "old-nb")
        os.makedirs(os.path.join(old, "cos"))
        with open(os.path.join(old, "cos", "AGENTS.md"), "w") as fh:
            fh.write("instruction set v1.9\n")
        r = subprocess.run(["bash", script], env=dict(env, LOOP1_WORKSPACES=old), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not on v1.10.2", r.stdout)
        half = os.path.join(self.tmp, "half-nb")
        os.makedirs(os.path.join(half, "cos"))
        with open(os.path.join(half, "cos", "AGENTS.md"), "w") as fh:
            fh.write("instruction set v1.10.2\n- Non-blocking by default (P-56, instruction set v1.11): x\n")
        r = subprocess.run(["bash", script], env=dict(env, LOOP1_WORKSPACES=half), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("only half of the change", r.stdout)

    def test_currency_rule_exactly_once_per_file_as_the_last_rule(self):
        import re
        with open(os.path.join(ROOT, "deploy", "loop8", "currency-rule-approved.md")) as fh:
            approved = fh.read()
        rule = re.search(r'^"(- Currency \(instruction set v<version>\):.*)"$', approved, re.M).group(1)
        for a, ver in (("coo", "v1.10.13"), ("cos", "v1.11.1"), ("cho", "v1.12"), ("cfo", "v1.14"), ("clo", "v1.4")):
            with self.subTest(agent=a):
                with open(os.path.join(self.w, a, "AGENTS.md")) as fh:
                    t = fh.read()
                self.assertEqual(t.count("Currency (instruction set"), 1)
                idx = -1 if a == "cos" else (-4 if a == "coo" else -3)  # the purchase and test-items rules (APR-0148, APR-0153) follow it for the other four; the COO also has the send call rule (APR-0157)
                self.assertEqual(t.rstrip("\n").split("\n")[idx], rule.replace("<version>", ver[1:]))  # the approved text has v<version>: one v only
                self.assertNotIn("instruction set vv", t)
                self.assertNotIn("<version>", t)
                r = subprocess.run(["git", "-C", os.path.join(self.w, a), "log", "--pretty=%s"], capture_output=True, text=True)
                self.assertIn("Loop 8 currency rule %s (APR-0147)" % ver, r.stdout.splitlines())

    def test_purchase_rule_exactly_once_per_file_as_the_last_rule(self):
        import re
        with open(os.path.join(ROOT, "deploy", "loop8", "p57-purchase-rule-approved.md")) as fh:
            rules = re.findall(r'^"(- Purchases \(P-57, instruction set v<version>\):.*)"$', fh.read(), re.M)
        self.assertEqual(len(rules), 3)
        # APR-0153 parts B and C change the COO and CFO purchase rules after they were installed; the version marker stays v1.10.14 and v1.15
        coo_rule = rules[1].replace("who owns the item", "which chief owns the item (CLO or CHO), never a person's name")
        cfo_rule = rules[2].replace("Reply to the COO in one sentence.", "Your reply to the PURCHASE message is your normal reply; never use sessions_send to the COO to confirm, answer or report on it.").replace("who owns the item", "the chief that owns the item (CLO or CHO), never a person's name")
        cfo_rule = cfo_rule.replace("When a planned purchase is paid, append a new paid line that names the event ID of the planned line.", "When a planned purchase is paid, append a new paid line that names the event ID of the planned line. The rule that an event ID already handled is not written again counts per event ID and status. A PURCHASE marked paid is new even when its event ID is the one of a planned line you already wrote: append the paid line. Skip a PURCHASE only when a line with the same event ID and the same status already exists, and then reply with the earlier result.")  # APR-0156
        want = {"coo": ("v1.10.14", coo_rule), "cho": ("v1.13", rules[0]), "clo": ("v1.5", rules[0]), "cfo": ("v1.19", cfo_rule)}
        for a, (ver, rule) in want.items():
            with self.subTest(agent=a):
                with open(os.path.join(self.w, a, "AGENTS.md")) as fh:
                    t = fh.read()
                self.assertEqual(t.count("Purchases (P-57, instruction set"), 1)
                self.assertEqual(t.rstrip("\n").split("\n")[-3 if a == "coo" else -2], rule.replace("<version>", ver[1:]))  # one v only; the test-items rule (APR-0153) is last now, and for the COO the send call rule (APR-0157) sits between
                self.assertNotIn("instruction set vv", t)
                self.assertNotIn("<version>", t)
                self.assertTrue(t.rstrip("\n").split("\n")[-4 if a == "coo" else -3].startswith("- Currency (instruction set "))  # right after the currency rule
                r = subprocess.run(["git", "-C", os.path.join(self.w, a), "log", "--pretty=%s"], capture_output=True, text=True)
                self.assertIn("Loop 8 purchase rule %s (APR-0148)" % ("v1.15" if a == "cfo" else ver), r.stdout.splitlines())  # the CFO marker moved to v1.17 in APR-0154
        with open(os.path.join(self.w, "cos", "AGENTS.md")) as fh:
            self.assertNotIn("Purchases (P-57", fh.read())  # the CoS does not change

    def test_purchase_upgrade_second_run_old_version_and_nothing_changed_when_one_is_not_ready(self):
        script = os.path.join(ROOT, "deploy", "loop8", "loop8-purchase-rule-upgrade.sh")
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        before = {}
        for a in PATHS:
            with open(os.path.join(self.w, a, "AGENTS.md"), "rb") as fh:
                before[a] = fh.read()
        r = subprocess.run(["bash", script], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.count("already has the purchase rule"), 4)
        for a in before:
            with open(os.path.join(self.w, a, "AGENTS.md"), "rb") as fh:
                self.assertEqual(fh.read(), before[a])
        # a file not on the expected old version: stop, and change nothing for the others
        mix = os.path.join(self.tmp, "mix-pur")
        for a, line in (("cfo", "- Currency (instruction set v1.14): x\n"), ("clo", "- Currency (instruction set v1.3): x\n")):
            os.makedirs(os.path.join(mix, a))
            with open(os.path.join(mix, a, "AGENTS.md"), "w") as fh:
                fh.write(line)
            subprocess.run(["git", "init", "-q"], cwd=os.path.join(mix, a), check=True)
            subprocess.run(["git", "add", "-A"], cwd=os.path.join(mix, a), check=True)
            subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "init"], cwd=os.path.join(mix, a), check=True)
        r = subprocess.run(["bash", script, "cfo", "clo"], env=dict(env, LOOP1_WORKSPACES=mix), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("clo is not on the expected old version", r.stdout)
        with open(os.path.join(mix, "cfo", "AGENTS.md")) as fh:
            self.assertNotIn("Purchases", fh.read())  # the cfo was ready but nothing was changed
        # a currency rule that is not the last rule is refused too, and the dry run changes nothing
        ok = os.path.join(self.tmp, "ok-pur")
        os.makedirs(os.path.join(ok, "clo"))
        with open(os.path.join(ok, "clo", "AGENTS.md"), "w") as fh:
            fh.write("- Currency (instruction set v1.4): x\n")
        subprocess.run(["git", "init", "-q"], cwd=os.path.join(ok, "clo"), check=True)
        subprocess.run(["git", "add", "-A"], cwd=os.path.join(ok, "clo"), check=True)
        subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "init"], cwd=os.path.join(ok, "clo"), check=True)
        r = subprocess.run(["bash", script, "clo", "--dry-run"], env=dict(env, LOOP1_WORKSPACES=ok), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("instruction set v1.5", r.stdout)
        self.assertNotIn("instruction set vv", r.stdout)
        with open(os.path.join(ok, "clo", "AGENTS.md")) as fh:
            self.assertNotIn("Purchases", fh.read())
        r = subprocess.run(["bash", script, "clo"], env=dict(env, LOOP1_WORKSPACES=ok), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("clo: v1.5 added the purchase rule", r.stdout)
        with open(os.path.join(ok, "clo", "AGENTS.md")) as fh:
            self.assertEqual(fh.read().count("Purchases (P-57, instruction set v1.5)"), 1)

    def test_defect_fix_rules_once_per_file_no_synthetic_no_vv_user_md_as_approved(self):
        import re
        with open(os.path.join(ROOT, "deploy", "loop8", "p59-defect-fix-approved.md")) as fh:
            approved = fh.read()
        real = re.search(r'put this one rule:\n"(- Real data.*?)"\n', approved, re.S).group(1)
        test = re.search(r'\n"(- Test items.*?)"\n', approved, re.S).group(1)
        user = re.search(r'exactly:\n"(# USER.md.*?)"\n', approved, re.S).group(1) + "\n"
        for a, ver in (("coo", "v1.10.15"), ("cos", "v1.11.2"), ("cho", "v1.14"), ("cfo", "v1.16"), ("clo", "v1.6")):  # the defect-fix markers (real data rule); the Test items rule is rewritten by P-60 below; APR-0154 moved only the CFO purchase rule to v1.17
            with self.subTest(agent=a):
                with open(os.path.join(self.w, a, "AGENTS.md")) as fh:
                    t = fh.read()
                lines = t.rstrip("\n").split("\n")
                self.assertEqual(sum(1 for l in lines if l.startswith("- Real data (instruction set")), 1)
                self.assertIn(real.replace("<version>", ver[1:]), lines)  # the approved text has v<version>: one v only
                self.assertEqual(sum(1 for l in lines if l.startswith("- Test items (instruction set")), 0 if a == "cos" else 1)
                if a != "cos":
                    newv = {"coo": "1.10.16", "cho": "1.15", "cfo": "1.18", "clo": "1.7"}[a]
                    p60 = test.replace("<version>", newv).replace("Leave it out of every total", "Record it like any other item when the CEO tells you about it. Leave it out of every total")  # APR-0155 Part A
                    self.assertEqual(lines[-1], p60)  # the last rule
                self.assertFalse([l for l in lines if "synthetic" in l.lower()], "a stale synthetic line is left")
                self.assertNotIn("instruction set vv", t)
                self.assertNotIn("<version>", t)
                self.assertIn("instruction set " + ver, t)  # the real data rule keeps its marker
                with open(os.path.join(self.w, a, "USER.md")) as fh:
                    self.assertEqual(fh.read(), user)
                self.assertNotIn("Alex Test", user)
                r = subprocess.run(["git", "-C", os.path.join(self.w, a), "log", "--pretty=%s"], capture_output=True, text=True)
                self.assertIn("Loop 8 defect fix %s (APR-0153)" % ver, r.stdout.splitlines())  # the CFO has one more commit after it (APR-0154)
        with open(os.path.join(self.w, "cfo", "AGENTS.md")) as fh:
            cfo = fh.read()
        self.assertIn("Your reply to the PURCHASE message is your normal reply; never use sessions_send to the COO to confirm, answer or report on it.", cfo)  # APR-0154 changed the Part B sentence
        self.assertNotIn("Reply to the COO in one sentence.", cfo)
        self.assertIn("the chief that owns the item (CLO or CHO), never a person's name", cfo)
        with open(os.path.join(self.w, "coo", "AGENTS.md")) as fh:
            self.assertIn("which chief owns the item (CLO or CHO), never a person's name", fh.read())

    def test_scenarios_and_regression_tests_state_their_own_facts_not_the_invented_persona(self):
        for rel in ("tests/scenario/overlap-conflict.md", "tests/scenario/cfo-entry.md", "tests/scenario/bad-sleep-reschedule.md",
                    "deploy/loop3/vm/regression-suite.sh", "deploy/loop3/structure-test/solo-run.sh"):
            with self.subTest(file=rel):
                with open(os.path.join(ROOT, rel)) as fh:
                    t = fh.read()
                self.assertNotIn("Alex Test", t)
                self.assertNotIn("synthetic: ", t)

    def test_defect_fix_upgrade_second_run_old_version_part_b_switch_and_nothing_changed_when_one_is_not_ready(self):
        script = os.path.join(ROOT, "deploy", "loop8", "loop8-defect-fix-upgrade.sh")
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        before = {}
        for a in PATHS:
            with open(os.path.join(self.w, a, "AGENTS.md"), "rb") as fh:
                before[a] = fh.read()
        r = subprocess.run(["bash", script], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.count("already has the defect fix"), 5)
        for a in before:
            with open(os.path.join(self.w, a, "AGENTS.md"), "rb") as fh:
                self.assertEqual(fh.read(), before[a])
        # a file not on the expected old version: stop, and change nothing for the others
        mix = os.path.join(self.tmp, "mix-fix")
        for a, line in (("cfo", "- All data in Loop 1 is synthetic. x\n- Purchases (P-57, instruction set v1.15): x\n"), ("clo", "- Purchases (P-57, instruction set v1.4): x\n")):
            os.makedirs(os.path.join(mix, a))
            with open(os.path.join(mix, a, "AGENTS.md"), "w") as fh:
                fh.write(line)
            with open(os.path.join(mix, a, "USER.md"), "w") as fh:
                fh.write("# USER.md - SYNTHETIC TEST PERSONA\n")
            subprocess.run(["git", "init", "-q"], cwd=os.path.join(mix, a), check=True)
            subprocess.run(["git", "add", "-A"], cwd=os.path.join(mix, a), check=True)
            subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "init"], cwd=os.path.join(mix, a), check=True)
        r = subprocess.run(["bash", script, "cfo", "clo"], env=dict(env, LOOP1_WORKSPACES=mix), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("clo is not on the expected old version", r.stdout)
        with open(os.path.join(mix, "cfo", "AGENTS.md")) as fh:
            self.assertNotIn("Real data", fh.read())  # the cfo was ready but nothing was changed
        # --no-part-b leaves the CFO reply sentence alone; the dry run changes nothing
        pb = os.path.join(self.tmp, "partb", "cfo")
        os.makedirs(pb)
        cfo_git = ["git", "-C", os.path.join(self.w, "cfo")]
        fix = subprocess.run(cfo_git + ["log", "-1", "--format=%H", "--grep=Loop 8 defect fix"], capture_output=True, text=True).stdout.strip()
        old_cfo = subprocess.run(cfo_git + ["show", fix + "~1:AGENTS.md"], capture_output=True, text=True).stdout
        with open(os.path.join(pb, "AGENTS.md"), "w") as fh:
            fh.write(old_cfo)
        with open(os.path.join(pb, "USER.md"), "w") as fh:
            fh.write("# USER.md - SYNTHETIC TEST PERSONA\n")
        subprocess.run(["git", "init", "-q"], cwd=pb, check=True)
        subprocess.run(["git", "add", "-A"], cwd=pb, check=True)
        subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "init"], cwd=pb, check=True)
        penv = dict(env, LOOP1_WORKSPACES=os.path.dirname(pb))
        r = subprocess.run(["bash", script, "cfo", "--dry-run"], env=penv, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(pb, "AGENTS.md")) as fh:
            self.assertEqual(fh.read(), old_cfo)
        r = subprocess.run(["bash", script, "cfo", "--no-part-b"], env=penv, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(pb, "AGENTS.md")) as fh:
            t = fh.read()
        self.assertIn("Reply to the COO in one sentence.", t)
        self.assertNotIn("do not use sessions_send to answer the COO", t)
        self.assertIn("the chief that owns the item (CLO or CHO), never a person's name", t)  # part C still applies
        self.assertNotIn("instruction set vv", t)

    def test_cfo_reply_upgrade_exact_sentence_second_run_old_version_and_only_the_cfo_file_changes(self):
        script = os.path.join(ROOT, "deploy", "loop8", "loop8-cfo-reply-upgrade.sh")
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        cfo_git = ["git", "-C", os.path.join(self.w, "cfo")]
        rev = subprocess.run(cfo_git + ["log", "-1", "--format=%H", "--grep=Loop 8 CFO reply v1.17 (APR-0154)"], capture_output=True, text=True).stdout.strip()  # P-60 (APR-0155) comes after it in the chain
        self.assertTrue(rev)
        old = subprocess.run(cfo_git + ["show", rev + "~1:AGENTS.md"], capture_output=True, text=True).stdout
        now = subprocess.run(cfo_git + ["show", rev + ":AGENTS.md"], capture_output=True, text=True).stdout
        new_s = "Your reply to the PURCHASE message is your normal reply; never use sessions_send to the COO to confirm, answer or report on it."
        self.assertEqual(now.count(new_s), 1)
        self.assertNotIn("Answer in your normal reply; do not use sessions_send to answer the COO.", now)
        self.assertEqual(now, old.replace("Answer in your normal reply; do not use sessions_send to answer the COO.", new_s).replace("- Purchases (P-57, instruction set v1.15):", "- Purchases (P-57, instruction set v1.17):"))  # nothing else changed
        self.assertNotIn("instruction set vv", now)
        r = subprocess.run(cfo_git + ["show", "--name-only", "--pretty=", rev], capture_output=True, text=True)
        self.assertEqual(r.stdout.split(), ["AGENTS.md"])
        at_rev = os.path.join(self.tmp, "reply-at-rev", "cfo")  # P-61 (APR-0156) moves the marker on later, so the second run is checked on the file as that script left it
        os.makedirs(at_rev)
        with open(os.path.join(at_rev, "AGENTS.md"), "w") as fh:
            fh.write(now)
        r = subprocess.run(["bash", script], env=dict(env, LOOP1_WORKSPACES=os.path.dirname(at_rev)), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("already has the reply sentence", r.stdout)
        # an older file: stop, nothing changed
        d = os.path.join(self.tmp, "reply-old", "cfo")
        os.makedirs(d)
        with open(os.path.join(d, "AGENTS.md"), "w") as fh:
            fh.write("- Purchases (P-57, instruction set v1.15): x Reply to the COO in one sentence.\n")
        r = subprocess.run(["bash", script, "--dry-run"], env=dict(env, LOOP1_WORKSPACES=os.path.dirname(d)), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not on the expected old version", r.stdout)
        # a v1.16 file with the old sentence: dry run changes nothing; a running gateway stops a real run
        with open(os.path.join(d, "AGENTS.md"), "w") as fh:
            fh.write("- Real data (instruction set v1.16): x\n- Purchases (P-57, instruction set v1.15): x Answer in your normal reply; do not use sessions_send to answer the COO.\n")
        r = subprocess.run(["bash", script, "--dry-run"], env=dict(env, LOOP1_WORKSPACES=os.path.dirname(d)), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("would change", r.stdout)
        with open(os.path.join(d, "AGENTS.md")) as fh:
            self.assertIn("v1.15", fh.read())

    def test_p60_upgrade_exact_wording_second_run_old_version_and_only_two_changes(self):
        script = os.path.join(ROOT, "deploy", "loop8", "loop8-p60-upgrade.sh")
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        rule = "- Test items (instruction set v%s): an item whose name starts with test- is a test. Record it like any other item when the CEO tells you about it. Leave it out of every total, list and answer unless the CEO asks for test items by name. Never edit or delete it."
        grocery = "append a new line for the weekly grocery budget (date, the new amount with its currency, the reason in one sentence, run ID, event ID) and say why in one sentence. Never edit the old line; the newest grocery line is the current budget."
        for a, ver in (("coo", "1.10.16"), ("cho", "1.15"), ("cfo", "1.18"), ("clo", "1.7")):
            with self.subTest(agent=a):
                gitw = ["git", "-C", os.path.join(self.w, a)]
                rev = subprocess.run(gitw + ["log", "-1", "--format=%H", "--grep=Loop 8 P-60 wording (APR-0155)"], capture_output=True, text=True).stdout.strip()
                self.assertTrue(rev)
                now = subprocess.run(gitw + ["show", rev + ":AGENTS.md"], capture_output=True, text=True).stdout
                before = subprocess.run(gitw + ["show", rev + "~1:AGENTS.md"], capture_output=True, text=True).stdout
                lines, old_lines = now.rstrip("\n").split("\n"), before.rstrip("\n").split("\n")
                self.assertEqual(lines[-1], rule % ver)
                self.assertEqual(len(lines), len(old_lines))
                changed = [i for i in range(len(lines)) if lines[i] != old_lines[i]]
                self.assertEqual(len(changed), 2 if a == "cfo" else 1)  # the rule, and for the CFO the grocery sentence in line 5 only
                if a == "cfo":
                    self.assertEqual(changed[0], 4)
                    self.assertIn(grocery, lines[4])
                    self.assertNotIn("adjust the weekly grocery budget line", now)
                self.assertNotIn("instruction set vv", now)
                self.assertEqual(now.count("Test items (instruction set"), 1)
                r = subprocess.run(gitw + ["show", "--name-only", "--pretty=", rev], capture_output=True, text=True)
                self.assertEqual(r.stdout.split(), ["AGENTS.md"])
        r = subprocess.run(["git", "-C", os.path.join(self.w, "cos"), "log", "--pretty=%s"], capture_output=True, text=True)
        self.assertNotIn("Loop 8 P-60 wording (APR-0155)", r.stdout)  # the CoS does not change
        r = subprocess.run(["bash", script], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.count("already on"), 4)
        # a file on a wrong old version: stop, and nothing changes for the others
        mix = os.path.join(self.tmp, "mix-p60")
        for a, v in (("cho", "1.14"), ("clo", "1.5")):
            os.makedirs(os.path.join(mix, a))
            with open(os.path.join(mix, a, "AGENTS.md"), "w") as fh:
                fh.write("- Test items (instruction set v%s): an item whose name starts with test- is a test. Leave it out of every total, list and answer unless the CEO asks for test items by name. Never edit or delete it.\n" % v)
            subprocess.run(["git", "init", "-q"], cwd=os.path.join(mix, a), check=True)
            subprocess.run(["git", "add", "-A"], cwd=os.path.join(mix, a), check=True)
            subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "init"], cwd=os.path.join(mix, a), check=True)
        r = subprocess.run(["bash", script, "cho", "clo"], env=dict(env, LOOP1_WORKSPACES=mix), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("clo is not on the expected old version", r.stdout)
        with open(os.path.join(mix, "cho", "AGENTS.md")) as fh:
            self.assertNotIn("Record it like any other item", fh.read())  # cho was ready, but nothing was changed
        r = subprocess.run(["bash", script, "cho", "--dry-run"], env=dict(env, LOOP1_WORKSPACES=mix), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("would change", r.stdout)
        with open(os.path.join(mix, "cho", "AGENTS.md")) as fh:
            self.assertNotIn("Record it like any other item", fh.read())

    def test_cfo_paid_upgrade_exact_sentence_second_run_old_version_and_only_one_line(self):
        script = os.path.join(ROOT, "deploy", "loop8", "loop8-cfo-paid-upgrade.sh")
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        cfo_git = ["git", "-C", os.path.join(self.w, "cfo")]
        rev = subprocess.run(cfo_git + ["log", "-1", "--format=%H", "--grep=Loop 8 CFO paid per status v1.19 (APR-0156)"], capture_output=True, text=True).stdout.strip()
        self.assertTrue(rev)
        old = subprocess.run(cfo_git + ["show", rev + "~1:AGENTS.md"], capture_output=True, text=True).stdout
        now = subprocess.run(cfo_git + ["show", rev + ":AGENTS.md"], capture_output=True, text=True).stdout
        anchor = "When a planned purchase is paid, append a new paid line that names the event ID of the planned line."
        new_s = "The rule that an event ID already handled is not written again counts per event ID and status. A PURCHASE marked paid is new even when its event ID is the one of a planned line you already wrote: append the paid line. Skip a PURCHASE only when a line with the same event ID and the same status already exists, and then reply with the earlier result."
        self.assertEqual(now, old.replace(anchor, anchor + " " + new_s).replace("- Purchases (P-57, instruction set v1.17):", "- Purchases (P-57, instruction set v1.19):"))
        self.assertEqual(now.count(new_s), 1)
        self.assertNotIn("instruction set vv", now)
        r = subprocess.run(cfo_git + ["show", "--name-only", "--pretty=", rev], capture_output=True, text=True)
        self.assertEqual(r.stdout.split(), ["AGENTS.md"])
        r = subprocess.run(["bash", script], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("already on v1.19", r.stdout)
        d = os.path.join(self.tmp, "paid-old", "cfo")
        os.makedirs(d)
        with open(os.path.join(d, "AGENTS.md"), "w") as fh:
            fh.write("- Purchases (P-57, instruction set v1.17): x " + anchor + "\n- Test items (instruction set v1.16): x\n")
        r = subprocess.run(["bash", script], env=dict(env, LOOP1_WORKSPACES=os.path.dirname(d)), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not on the expected old version", r.stdout)
        with open(os.path.join(d, "AGENTS.md")) as fh:
            self.assertNotIn("counts per event ID and status", fh.read())

    def test_coo_send_upgrade_exact_rule_after_the_purchases_rule_second_run_old_version_and_only_one_line(self):
        script = os.path.join(ROOT, "deploy", "loop8", "loop8-coo-send-upgrade.sh")
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        coo_git = ["git", "-C", os.path.join(self.w, "coo")]
        rev = subprocess.run(coo_git + ["log", "-1", "--format=%H", "--grep=Loop 8 COO send call v1.10.17 (APR-0157)"], capture_output=True, text=True).stdout.strip()
        self.assertTrue(rev)
        old = subprocess.run(coo_git + ["show", rev + "~1:AGENTS.md"], capture_output=True, text=True).stdout.rstrip("\n").split("\n")
        now = subprocess.run(coo_git + ["show", rev + ":AGENTS.md"], capture_output=True, text=True).stdout.rstrip("\n").split("\n")
        rule = "- Send call (P-62, instruction set v1.10.17): every sessions_send you make to another agent uses exactly these fields: sessionKey agent:<id>:main (the id is cfo, clo, cho or cos), message (the whole task in plain words), mode followup, timeoutSeconds 240. Never set watch. Never use mode notify or resume. Do not look up the tool's API files or list sessions first. The returned reply is the result. Resend the same message once, with the same fields, only if the call failed or returned queued and no reply came; never resend after a reply. Send the CFO each purchase once per item and status: if you already sent it in this conversation, do not send it again, even when a chief sends you the same PURCHASE or the event ID differs, and tell that chief the CFO already has it. When you route a purchase that the CEO told you to a chief to record, end your message with: The CFO has been told; do not send PURCHASE."
        self.assertEqual(len(now), len(old) + 1)
        k = [i for i, l in enumerate(old) if l.startswith("- Purchases (P-57, instruction set v1.10.14):")][0]
        self.assertEqual(now, old[:k + 1] + [rule] + old[k + 1:])  # one new line right after the Purchases rule, nothing else changed
        self.assertEqual(now[-1].split(":")[0], "- Test items (instruction set v1.10.16)")  # the test-items rule stays last
        self.assertEqual("\n".join(now).count("mode followup"), 1)
        self.assertNotIn("instruction set vv", "\n".join(now))
        r = subprocess.run(coo_git + ["show", "--name-only", "--pretty=", rev], capture_output=True, text=True)
        self.assertEqual(r.stdout.split(), ["AGENTS.md"])
        r = subprocess.run(["bash", script], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertIn("already on v1.10.17", r.stdout)
        d = os.path.join(self.tmp, "send-old", "coo")
        os.makedirs(d)
        with open(os.path.join(d, "AGENTS.md"), "w") as fh:
            fh.write("- Purchases (P-57, instruction set v1.10.14): x\n- Test items (instruction set v1.10.15): x\n")
        r = subprocess.run(["bash", script], env=dict(env, LOOP1_WORKSPACES=os.path.dirname(d)), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not on the expected old version", r.stdout)
        with open(os.path.join(d, "AGENTS.md")) as fh:
            self.assertNotIn("Send call", fh.read())

    def test_currency_upgrade_second_run_old_version_and_cos_not_ready(self):
        script = os.path.join(ROOT, "deploy", "loop8", "loop8-currency-rule-upgrade.sh")
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        before = {}
        for a in PATHS:
            with open(os.path.join(self.w, a, "AGENTS.md"), "rb") as fh:
                before[a] = fh.read()
        r = subprocess.run(["bash", script], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.count("already has the currency rule"), 5)
        for a in before:
            with open(os.path.join(self.w, a, "AGENTS.md"), "rb") as fh:
                self.assertEqual(fh.read(), before[a])
        old = os.path.join(self.tmp, "old-cur")
        os.makedirs(os.path.join(old, "cfo"))
        with open(os.path.join(old, "cfo", "AGENTS.md"), "w") as fh:
            fh.write("- Domains (instruction set v1.12): x\n")
        r = subprocess.run(["bash", script, "cfo"], env=dict(env, LOOP1_WORKSPACES=old), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not on the expected old version", r.stdout)
        # a CoS still on v1.10.2 is reported as not done and does not stop the others
        mix = os.path.join(self.tmp, "mix-cur")
        for a, line in (("cos", "instruction set v1.10.2\n"), ("clo", "- Domains (instruction set v1.3): x\n")):
            os.makedirs(os.path.join(mix, a))
            with open(os.path.join(mix, a, "AGENTS.md"), "w") as fh:
                fh.write(line)
            subprocess.run(["git", "init", "-q"], cwd=os.path.join(mix, a), check=True)
            subprocess.run(["git", "add", "-A"], cwd=os.path.join(mix, a), check=True)
            subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@x", "commit", "-qm", "init"], cwd=os.path.join(mix, a), check=True)
        r = subprocess.run(["bash", script, "cos", "clo"], env=dict(env, LOOP1_WORKSPACES=mix), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("cos: not on v1.11 yet", r.stdout)
        self.assertIn("clo: v1.4 added the currency rule", r.stdout)
        with open(os.path.join(mix, "cos", "AGENTS.md")) as fh:
            self.assertNotIn("Currency", fh.read())

    def test_domain_upgrade_second_run_and_old_version(self):
        script = os.path.join(ROOT, "deploy", "loop8", "loop8-domain-rule-upgrade.sh")
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        before = {}
        for a in ("cho", "cfo", "clo"):
            with open(os.path.join(self.w, a, "AGENTS.md"), "rb") as fh:
                before[a] = fh.read()
        r = subprocess.run(["bash", script], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.count("already has the domain rule"), 3)
        for a in before:
            with open(os.path.join(self.w, a, "AGENTS.md"), "rb") as fh:
                self.assertEqual(fh.read(), before[a])
        old = os.path.join(self.tmp, "old-domain")
        os.makedirs(os.path.join(old, "cfo"))
        with open(os.path.join(old, "cfo", "AGENTS.md"), "w") as fh:
            fh.write("- New topics (instruction set v1.11): x\n")
        r = subprocess.run(["bash", script, "cfo"], env=dict(env, LOOP1_WORKSPACES=old), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not on v1.12", r.stdout)

    def test_topic_upgrade_second_run_and_old_version_and_seeding(self):
        script = os.path.join(ROOT, "deploy", "loop8", "loop8-topic-rule-upgrade.sh")
        env = dict(os.environ, HOME=self.home, PATH=self.bin + os.pathsep + os.environ["PATH"])
        before = {}
        for a in ("cho", "cfo", "clo"):
            with open(os.path.join(self.w, a, "AGENTS.md"), "rb") as fh:
                before[a] = fh.read()
        r = subprocess.run(["bash", script], env=env, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.count("already has the topic rule"), 3)
        for a in before:
            with open(os.path.join(self.w, a, "AGENTS.md"), "rb") as fh:
                self.assertEqual(fh.read(), before[a])
        # an agent not on the old version is refused
        old = os.path.join(self.tmp, "old-topic")
        os.makedirs(os.path.join(old, "cho"))
        with open(os.path.join(old, "cho", "AGENTS.md"), "w") as fh:
            fh.write("instruction set v1.8\n")
        r = subprocess.run(["bash", script, "cho"], env=dict(env, LOOP1_WORKSPACES=old), capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("not on v1.9", r.stdout)
        # seeding: names only, never the content, never topics.md itself
        seed = os.path.join(self.tmp, "seed")
        os.makedirs(os.path.join(seed, "cfo", "state"))
        subprocess.run(["git", "init", "-q"], cwd=os.path.join(seed, "cfo"), check=True)
        with open(os.path.join(seed, "cfo", "AGENTS.md"), "w") as fh:
            fh.write("instruction set v1.11\n")
        with open(os.path.join(seed, "cfo", "state", "budget.md"), "w") as fh:
            fh.write("SECRET-CONTENT-MARKER 123\n")
        r = subprocess.run(["bash", script, "cfo"], env=dict(env, LOOP1_WORKSPACES=seed), capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        with open(os.path.join(seed, "cfo", "state", "topics.md")) as fh:
            idx = fh.read()
        self.assertIn("state/budget.md", idx)
        self.assertNotIn("SECRET-CONTENT-MARKER", idx)
        self.assertNotIn("topics.md |", idx)
        r = subprocess.run(["bash", script, "cfo"], env=dict(env, LOOP1_WORKSPACES=seed), capture_output=True, text=True)
        self.assertIn("already has the topic rule", r.stdout)
        with open(os.path.join(seed, "cfo", "AGENTS.md")) as fh:
            self.assertEqual(fh.read().count("- New topics (instruction set"), 1)

    def test_no_real_channel_id_in_the_repo_copies(self):
        for a, d in PATHS.items():
            with open(os.path.join(ROOT, "agent-files", d, "AGENTS.md"), "rb") as fh:
                data = fh.read()
            for tag in (b"{{COS_CHANNEL_ID}}", b"{{CHO_CHANNEL_ID}}", b"{{CFO_CHANNEL_ID}}", b"{{CLO_CHANNEL_ID}}"):
                self.assertLessEqual(data.count(tag), 1)
            self.assertNotRegex(data.decode(), r"\b[CG][0-9A-Z]{9,}\b")


if __name__ == "__main__":
    unittest.main()
