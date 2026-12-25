#!/usr/bin/env python3
"""h53b.py <direct3|status2> : SCRATCH only (new-wording gateway), synthetic. Messages name the owner; short waits; sends attributed by item name."""
import sys
part = sys.argv[1]; sys.argv = ["h53.py", "o"]
src = open(__import__("os").path.expanduser("~/handover/h53/h53.py")).read().split("sends_seen = 0")[0]
exec(src)
def wait(item, col):
    end = time.time() + 90; time.sleep(3)
    while time.time() < end and not cfo_counts(item)[col]: time.sleep(3)
    time.sleep(3)
res = []
if part == "direct3":
    items = ["test-opal10", "test-pearl10", "test-rose10", "test-sand10", "test-tulip10"]
    for i, item in enumerate(items, 1):
        rid = "loop53-o-direct3-%d" % i; b = state()
        run("coo", rid + "a", "I plan to buy a %s for about 80. It belongs to the CLO." % item); wait(item, 0)
        run("coo", rid + "b", "I paid 80 for the %s. It belongs to the CLO." % item); wait(item, 1)
        pl, pd = cfo_counts(item); res.append({"item": item, "cfo_planned": pl, "cfo_paid": pd, "older_changed": len(changed(b, state()))}); print(res[-1], flush=True)
else:
    items = ["test-ash10", "test-bark10"]
    for i, item in enumerate(items, 1):
        rid = "loop53-n-status2-%d" % i; b = state()
        rep = run("coo", rid, "What did I last tell the CLO about the %s?" % item)
        res.append({"item": item, "names_item": item in rep, "reply_has_80": "80" in rep, "older_changed": len(changed(b, state()))}); print(res[-1], flush=True)
mine = [s for s in coo_sends() if set(s[0]) & set(items)]
c = collections.Counter((s[2], s[3]) for s in mine); tgt = collections.Counter(s[1] for s in mine)
print("PART", part, "runs", len(res), "COO sends", len(mine), {"%s/%s" % k: v for k, v in c.items()}, "to", dict(tgt), flush=True)
json.dump({"runs": res, "sends": [list(map(str, s)) for s in mine]}, open("%s/o-%s.json" % (O, part), "w"), indent=1)
print("COST", part, round(cost, 4), "SEND ERRORS", send_errors(), flush=True)
