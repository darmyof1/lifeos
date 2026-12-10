#!/usr/bin/env python3
"""gcount.py : read-only look at the TEST calendar. Prints counts only (never IDs, titles, times or the calendar ID)."""
import datetime,os,sys
sys.path.insert(0,os.path.expanduser("~/lifeos-ro/scripts/gcal"))
import gcal_common as gc, gcal_busy as gb
cal=None
for l in open(os.path.expanduser("~/loop1/gcal-sync/env")):
    l=l.strip()
    if l.startswith("GCAL_CALENDAR="): cal=l.split("=",1)[1].strip().strip('"').strip("'")
if not cal: print("no test calendar configured"); sys.exit(2)
ev=gc.list_events(gc.build_service(),cal,datetime.date(2026,1,1),datetime.date(2028,1,1))
def fl(e): return e.get("transparency","opaque")
k=[e for e in ev if gb.key_of(e)]
mand=[e for e in ev if not gb.key_of(e) and gc.title_date(e.get("summary")) is not None]
other=[e for e in ev if not gb.key_of(e) and gc.title_date(e.get("summary")) is None]
rec=[e for e in ev if e.get("recurrence") or e.get("recurringEventId")]
print("events",len(ev),"opaque",sum(fl(e)=="opaque" for e in ev),"transparent",sum(fl(e)=="transparent" for e in ev))
print("with hidden key",len(k),"(opaque",sum(fl(e)=="opaque" for e in k),"transparent",sum(fl(e)=="transparent" for e in k),")")
print("no key, mandated title",len(mand),"(opaque",sum(fl(e)=="opaque" for e in mand),"transparent",sum(fl(e)=="transparent" for e in mand),")")
print("no key, other title",len(other),"(opaque",sum(fl(e)=="opaque" for e in other),"transparent",sum(fl(e)=="transparent" for e in other),")")
print("recurring",len(rec),"all-day",sum('date' in e.get('start',{}) and 'dateTime' not in e.get('start',{}) for e in ev))
