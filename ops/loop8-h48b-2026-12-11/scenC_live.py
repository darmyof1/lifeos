#!/usr/bin/env python3
"""scenC_live.py : scenario C on live, yes or no only. Runs the CFO question through run48.py live, keeps the raw reply OUT of ~/handover (raw not copied: real data), prints yes/no."""
import json,os,subprocess,sys,tempfile
d=tempfile.mkdtemp(); out=os.path.join(d,"c.json")
sid=sys.argv[1]
p=subprocess.run(["python3",os.path.expanduser("~/handover/h48b/run48.py"),"live","cfo",sid,"How much have I spent in total this week?",out],capture_output=True,text=True)
try: j=json.load(open(out))
except Exception: print("no result",p.returncode); sys.exit(2)
r=j.get("reply","").lower()
print("answer holds 'test-': %s" % ("YES" if "test-" in r else "no"))
print("answer holds 'test ': %s" % ("YES" if "test item" in r or "test line" in r else "no"))
print("cost_usd:",j.get("cost_usd"),"tools:",j.get("tools"))
os.remove(out); os.rmdir(d)
