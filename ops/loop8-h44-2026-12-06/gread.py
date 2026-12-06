#!/usr/bin/env python3
"""gread.py count <from> <to> | get <event-id> : read-only look at the TEST calendar. Prints counts, flag and dates only (never IDs, titles or the calendar ID)."""
import datetime,os,sys
sys.path.insert(0,os.path.expanduser("~/lifeos-ro/scripts/gcal"))
import gcal_common as gc
def flag(e): return e.get('transparency','opaque')
def allday(e): return 'date' in e.get('start',{}) and 'dateTime' not in e.get('start',{})
cal=None
for l in open(os.path.expanduser("~/loop1/gcal-sync/env")):
    l=l.strip()
    if l.startswith("GCAL_CALENDAR=") : cal=l.split("=",1)[1].strip().strip('"').strip("'")
if not cal: print("no test calendar configured"); sys.exit(2)
svc=gc.build_service()
if sys.argv[1]=="count":
    a=datetime.date.fromisoformat(sys.argv[2]); b=datetime.date.fromisoformat(sys.argv[3])
    ev=gc.list_events(svc,cal,a,b)
    t=sum(1 for e in ev if flag(e)=="transparent"); ad=sum(1 for e in ev if allday(e))
    print("events",len(ev),"transparent",t,"opaque",len(ev)-t,"all-day",ad)
elif sys.argv[1]=="get":
    e=gc.get_event(svc,cal,sys.argv[2]); s,en=e["start"],e["end"]
    print("kind","all-day" if allday(e) else "timed","flag",flag(e),"start",s.get("date",s.get("dateTime")),"end",en.get("date",en.get("dateTime")))
