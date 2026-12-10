#!/usr/bin/env python3
"""gcount47.py <label> : read-only counts of the TEST calendar and the CoS journal (H47). Counts and one hash only.
Writes per-event hashes (title+times, no names) to ~/start47/<label>-hashes.txt on the VM only."""
import datetime,hashlib,os,sys,collections
sys.path.insert(0,os.path.expanduser("~/lifeos-ro/scripts/gcal"))
import gcal_common as gc, gcal_busy as gb, gcal_sync as gs
label=sys.argv[1]
cal=None
for l in open(os.path.expanduser("~/loop1/gcal-sync/env")):
    l=l.strip()
    if l.startswith("GCAL_CALENDAR="): cal=l.split("=",1)[1].strip().strip('"').strip("'")
ev=gc.list_events(gc.build_service(),cal,datetime.date(2026,1,1),datetime.date(2028,1,1))
fl=lambda e:e.get("transparency","opaque")
k=[e for e in ev if gb.key_of(e)]
print("events",len(ev),"opaque",sum(fl(e)=="opaque" for e in ev),"transparent",sum(fl(e)=="transparent" for e in ev))
print("with hidden key",len(k),"(opaque",sum(fl(e)=="opaque" for e in k),"transparent",sum(fl(e)=="transparent" for e in k),")")
print("without key",len(ev)-len(k),"(opaque",sum(fl(e)=="opaque" for e in ev if not gb.key_of(e)),"transparent",sum(fl(e)=="transparent" for e in ev if not gb.key_of(e)),")")
hs=sorted(hashlib.sha256(("%s|%s|%s"%(e.get("summary"),e.get("start"),e.get("end"))).encode()).hexdigest() for e in ev)
open(os.path.expanduser("~/start47/%s-hashes.txt"%label),"w").write("\n".join(hs)+"\n")
print("title+times hash of all events:",hashlib.sha256("\n".join(hs).encode()).hexdigest()[:16])
ent=gs.parse_journal(open(os.path.expanduser(gs.DEFAULT_JOURNAL),encoding="utf-8").read())
latest,_=gs.latest_by_name(ent)
c=collections.Counter(e.status for e in latest)
print("journal names by latest status:",dict(sorted(c.items())))
ad=collections.Counter()
for e in latest:
    try:
        s,en,_m=gs.entry_times(gs.written_entry_of(ent,e) if e.status=="pushed" else e,gc.DEFAULT_TZ)
        if gs.is_allday_entry(s,en): ad[e.status]+=1
    except Exception: ad["unreadable"]+=1
print("all-day journal names by latest status:",dict(sorted(ad.items())))
