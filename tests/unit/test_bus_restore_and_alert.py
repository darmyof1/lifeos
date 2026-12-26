"""Handover 56, Part 1 (APR-0162): restore test of the bus store from a backup archive (point 9) and the gateway error alert (point 10)."""
import io, os, shutil, sqlite3, subprocess, tarfile, tempfile, time, unittest, hashlib


def _rd(p, mode="r"):
    with open(p, mode, **({} if "b" in mode else {"encoding": "utf-8"})) as f: return f.read()


def _wr(p, text, mode="w"):
    with open(p, mode, encoding="utf-8") as f: f.write(text)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RESTORE = os.path.join(ROOT, "scripts", "ops", "restore-bus-check.sh")
ALERT = os.path.join(ROOT, "scripts", "ops", "gateway-error-alert.sh")


def make_store(path, events=3):
    c = sqlite3.connect(path)
    c.executescript("create table events (id text primary key, state text); create table writes (event_id text, tag text, line text, done integer); create table notices (event_id text primary key, text text);")
    for i in range(events):
        c.execute("insert into events values (?, 'done')", ("bus-%d" % i,)); c.execute("insert into writes values (?, '', 'x', 1)", ("bus-%d" % i,))
    c.execute("insert into events values ('bus-f', 'failed')"); c.execute("insert into notices values ('bus-f', 'n')"); c.commit(); c.close()


class Restore(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="bus-restore-"); self.addCleanup(shutil.rmtree, self.d, True)
        self.live = self.d + "/live.sqlite"; make_store(self.live)

    def archive(self, damage=False):
        src = self.d + "/copy.sqlite"; s = sqlite3.connect(self.live); t = sqlite3.connect(src); s.backup(t); t.close(); s.close()
        data = _rd(src, "rb")
        if damage: data = data[:100] + b"\xff" * 3900 + data[4000:]
        path = self.d + "/backup.tar"
        with tarfile.open(path, "w") as tf:
            ti = tarfile.TarInfo("./bus/bus.sqlite"); ti.size = len(data); tf.addfile(ti, io.BytesIO(data))
            line = ("%s  ./bus/bus.sqlite\n" % hashlib.sha256(data).hexdigest()).encode()
            ti = tarfile.TarInfo("./FILES.sha256"); ti.size = len(line); tf.addfile(ti, io.BytesIO(line))
        return path

    def test_9_restore_from_an_archive_gives_equal_counts_and_a_good_integrity_check(self):
        r = subprocess.run(["bash", RESTORE, self.archive(), self.live], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertIn("integrity ok", r.stdout); self.assertIn("counts equal", r.stdout)

    def test_9_a_store_that_changed_since_the_backup_is_said_to_differ(self):
        a = self.archive(); c = sqlite3.connect(self.live); c.execute("insert into events values ('bus-new','done')"); c.commit(); c.close()
        r = subprocess.run(["bash", RESTORE, a, self.live], capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0); self.assertIn("counts differ", r.stdout)

    def test_9_a_damaged_copy_fails_the_check(self):
        r = subprocess.run(["bash", RESTORE, self.archive(damage=True), self.live], capture_output=True, text=True); self.assertNotEqual(r.returncode, 0); self.assertIn("integrity", r.stdout)


class GatewayAlert(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp(prefix="gw-alert-"); self.addCleanup(shutil.rmtree, self.d, True)
        os.makedirs(self.d + "/logs"); self.rec = self.d + "/alerts.txt"
        _wr(self.d + "/notify.sh", '#!/bin/bash\necho "$1|$2" >> "%s"\n' % self.rec); os.chmod(self.d + "/notify.sh", 0o755)
        self.env = dict(os.environ, LOOP1_LOG_DIR=self.d + "/logs", LOOP1_NOTIFY=self.d + "/notify.sh", LOOP1_ALERT_STATE=self.d + "/last", TZ="UTC")

    def log(self, lines, when=None):
        t = when or time.time(); day = time.strftime("%Y-%m-%d", time.gmtime(t))
        with open(self.d + "/logs/openclaw-%s.log" % day, "a") as f:
            for x in lines: f.write("%s %s\n" % (time.strftime("%Y-%m-%dT%H:%M:%S.000+00:00", time.gmtime(t)), x))

    def run_it(self):
        return subprocess.run(["bash", ALERT], env=self.env, capture_output=True, text=True)

    def alerts(self):
        return _rd(self.rec).strip().split("\n") if os.path.exists(self.rec) else []

    def test_10_a_billing_error_sends_one_alert_with_counts_only(self):
        self.log(["[openai-transport] error code=insufficient_quota SECRET-ITEM-TEXT", "returned a billing error SECRET-ITEM-TEXT", "normal line"])
        r = self.run_it(); self.assertEqual(r.returncode, 0); a = self.alerts(); self.assertEqual(len(a), 1)
        self.assertNotIn("SECRET-ITEM-TEXT", a[0]); self.assertIn("2", a[0])

    def test_10_at_most_one_alert_per_hour(self):
        self.log(["returned a billing error"]); self.run_it(); self.log(["returned a billing error"]); self.run_it(); self.assertEqual(len(self.alerts()), 1)
        past = time.time() - 3700; os.utime(self.d + "/last", (past, past)); self.log(["returned a billing error"]); self.run_it(); self.assertEqual(len(self.alerts()), 2)

    def test_10_a_login_error_counts_and_a_clean_log_sends_nothing(self):
        self.log(["normal", "all fine"]); self.run_it(); self.assertEqual(self.alerts(), [])
        self.log(["provider authentication_error: login required"]); self.run_it(); self.assertEqual(len(self.alerts()), 1)

    def test_10_old_errors_do_not_alert_again(self):
        self.log(["returned a billing error"], when=time.time() - 7200); self.run_it(); self.assertEqual(self.alerts(), [])

    def test_10_json_log_lines_use_their_own_time(self):
        day = time.strftime("%Y-%m-%d", time.gmtime())
        def add(t):
            with open(self.d + "/logs/openclaw-%s.log" % day, "a") as f: f.write('{"0":"returned a billing error","time":"%s"}\n' % time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime(t)))
        add(time.time() - 7200); self.run_it(); self.assertEqual(self.alerts(), [])
        add(time.time()); self.run_it(); self.assertEqual(len(self.alerts()), 1)

    def test_10_a_failing_alert_command_never_fails_the_script(self):
        self.log(["returned a billing error"]); self.env["LOOP1_NOTIFY"] = "/nonexistent"; self.assertEqual(self.run_it().returncode, 0)


if __name__ == "__main__":
    unittest.main()
