#!/usr/bin/env python3
"""readback.py : for every journal line holding "test-" with a pushed status and a Google ID, print name, kind, flag and dates (no IDs). Latest pushed line per name."""
import os,re,subprocess
J=os.path.expanduser("~/loop1/workspaces/cos/state/calendar-journal.md"); PY=os.path.expanduser("~/.local/share/pipx/venvs/gcalcli/bin/python")
last={}
for l in open(J):
    p=[x.strip() for x in l.split("|")]
    if len(p)>=8 and "test-" in p[0] and p[3]=="pushed":
        m=re.search(r"google=(\S+?)(;|$)",p[7]); 
        if m: last[p[0]]=m.group(1)
for n,i in last.items():
    r=subprocess.run([PY,os.path.expanduser("~/handover/h44/gread.py"),"get",i],capture_output=True,text=True)
    print(n,"->",(r.stdout.strip() or r.stderr.strip()[-80:]))
