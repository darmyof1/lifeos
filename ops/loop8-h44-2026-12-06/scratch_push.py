#!/usr/bin/env python3
"""scratch_push.py <journal> : the push job in --dry-run against an in-memory fake calendar (no Google, no network). Prints what it would send."""
import os,sys,tempfile
W=os.path.expanduser("~/work44")
sys.path.insert(0,W+"/scripts/gcal"); sys.path.insert(0,W+"/tests/unit")
import gcal_sync as gs
from test_gcal_scripts import FakeService
svc=FakeService(); svc.store.clear()
st=tempfile.mkdtemp()
code,counts=gs.sync(svc,"fake-calendar",sys.argv[1],st,lambda m:None,"America/Santo_Domingo",dry_run=True,out=print)
print("exit",code,counts,"| writes to the fake calendar:",len(svc.writes()))
