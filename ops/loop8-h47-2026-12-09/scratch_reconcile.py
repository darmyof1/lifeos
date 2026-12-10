#!/usr/bin/env python3
"""Part 1 of handover 47: a fake Google service (no network) with a mix of events; dry run, apply, second run. Synthetic names only."""
import contextlib, io, os, sys, tempfile
W = os.path.expanduser("~/work47")
sys.path[:0] = [W + "/tests/unit", W + "/scripts/gcal"]
sys.dont_write_bytecode = True
import gcal_busy as gb, gcal_sync as gs
from test_gcal_scripts import FakeService, CAL
from test_gcal_sync import jl, HEADER

def ent(name, day, event, gid, block=False, pushed=True):
    s, e = "2027-02-%02d 10:00" % day, "2027-02-%02d 11:00" % day
    out = jl(name, s, e, "written", event=event, detail="block=busy" if block else "")
    return out + (jl(name, s, e, "pushed", event=event, by="sync", detail="google=" + gid) if pushed else "")
def t(day): return "2027-02-%02dT10:00:00-04:00" % day, "2027-02-%02dT11:00:00-04:00" % day
svc = FakeService(); rows = []; n = [0]
def add(kind, day, flag, key=None, block=False, title=None, shift=0):
    n[0] += 1; gid = "g%d" % n[0]; name = "CHO - test-%s - 02%02d2027-%04d" % (kind, day, n[0])
    s, e = t(day)
    extra = {"transparency": flag} if flag else {}
    if key == "same": extra["extendedProperties"] = {"private": {gb.KEY_FIELD: "ev%d" % n[0]}}
    if key == "other": extra["extendedProperties"] = {"private": {gb.KEY_FIELD: "evX"}}
    svc.add(gid, "busy" if key else (title or name), s, e, **extra)
    rows.append(ent(name, day, "ev%d" % n[0], gid, block))
add("keyed-opaque-plain", 1, None, "same")                 # to free
add("keyed-opaque-plain2", 2, "opaque", "same")            # to free
add("keyed-free-plain", 3, "transparent", "same")          # right
add("keyed-block-opaque", 4, "opaque", "same", block=True) # right, stays busy
add("keyed-block-free", 5, "transparent", "same", block=True)  # to busy
add("keyed-wrongkey", 6, None, "other")                    # key mismatch
add("titled-opaque", 7, None)                              # no key: only counted
add("titled-free", 8, "transparent")                       # no key: only counted
rows.append(ent("CHO - test-gone - 02092027-9999", 9, "evG", "gone"))  # not found
tmp = tempfile.mkdtemp(); j = os.path.join(tmp, "calendar-journal.md"); open(j, "w").write(HEADER + "".join(rows))
snap = {k: dict(v) for k, v in svc.store.items()}
def run(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        code = gs.main(["--journal", j, "--state-dir", tmp + "/state", "--calendar", CAL, "--reconcile-flags"] + list(argv), service=svc)
    return code, buf.getvalue().strip()
def writes(): return len([c for c in svc.calls if c[0] in ("insert", "patch", "delete")])
def flags(): return sorted((e.get("transparency", "opaque")) for e in svc.store.values() if e["id"].startswith("g"))
print("events", len([k for k in svc.store if k.startswith("g")]), "flags", {f: flags().count(f) for f in set(flags())})
print("1 dry run (default):", run()); print("   api writes:", writes())
print("2 apply:", run("--apply")); print("   api writes (patches only):", writes(), "inserts/deletes:", len([c for c in svc.calls if c[0] in ("insert", "delete")]))
print("   flags after:", {f: flags().count(f) for f in set(flags())})
diff = [k for k, v in svc.store.items() if k in snap and {a: b for a, b in v.items() if a != "transparency"} != {a: b for a, b in snap[k].items() if a != "transparency"}]
print("   events whose title, times or anything but the flag changed:", len(diff))
print("3 second run:", run("--apply")); print("   api writes in total still:", writes())
print("journal lines added by the job:", len(open(j).read().splitlines()) - len((HEADER + "".join(rows)).splitlines()))
