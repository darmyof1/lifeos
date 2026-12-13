#!/usr/bin/env python3
"""findpre.py <agent> <state file name> : find in the agent's own session record a block of lines whose sha256 equals a recorded pre-batch snapshot. Counts and yes/no only. Writes the block to ~/start50 (VM only)."""
import sqlite3,json,os,hashlib,sys,subprocess
agent,fname=sys.argv[1],sys.argv[2]; key=agent+"/state/"+fname
W=os.path.expanduser("~/loop1/workspaces/")
snaps={}
for fp in ("~/handover-archive-pre48b/h48/fp-after.txt","~/handover-archive-pre50/h48b/fp-before.txt","~/handover-archive-pre50/h48b/fp-after.txt"):
    for l in open(os.path.expanduser(fp)):
        c,sha,name=l.split()
        if name==key: snaps[sha]=(int(c),fp.split("/")[-2])
p=os.path.expanduser("~/loop1/state/agents/%s/agent/openclaw-agent.sqlite"%agent)
c=sqlite3.connect("file:"+p+"?mode=ro",uri=True)
def walk(o):
    if isinstance(o,str): yield o
    elif isinstance(o,dict):
        for v in o.values(): yield from walk(v)
    elif isinstance(o,list):
        for v in o: yield from walk(v)
blobs=set()
for (t,) in c.execute("select name from sqlite_master where type='table'").fetchall():
    try: rows=c.execute('select * from "%s"'%t).fetchall()
    except Exception: continue
    for row in rows:
        for v in row:
            if isinstance(v,str) and len(v)>40:
                try: d=json.loads(v) if v[0] in "{[" else v
                except Exception: d=v
                for s in walk(d):
                    if "\n" in s: blobs.add(s)
best=None
for s in blobs:
    L=s.split("\n")
    for sha,(cn,src) in snaps.items():
        for st in range(0,len(L)-cn+1):
            blk=L[st:st+cn]
            if hashlib.sha256(("\n".join(blk)+"\n").encode()).hexdigest()==sha:
                if best is None or cn>best[0]: best=(cn,src,blk)
print("snapshots known:",sorted((v[0],v[1]) for v in snaps.values()),"| blobs searched:",len(blobs))
if not best: print("EXACT PRE-BATCH BLOCK FOUND: no"); sys.exit(0)
cn,src,blk=best
print("EXACT PRE-BATCH BLOCK FOUND: yes,",cn,"lines, sha equals the snapshot",src)
open(os.path.expanduser("~/start50/%s-%s.prebatch"%(agent,fname)),"w").write("\n".join(blk)+"\n")
cur=open(W+agent+"/state/"+fname,errors="replace").read().split("\n")
diff=[i+1 for i in range(cn) if i>=len(cur) or cur[i]!=blk[i]]
print("lines of the block that differ in the file now:",len(diff),"at line numbers",diff)
for i in diff:
    t=blk[i-1]; u=cur[i-1] if i-1<len(cur) else ""
    print("  line",i,"| now holds test-:", "test-" in u.lower(),"| old holds test-:","test-" in t.lower(),"| old length",len(t),"now length",len(u))
if agent=="cfo":
    head=subprocess.run(["git","-C",W+"cfo","show","HEAD:state/budget.md"],capture_output=True,text=True).stdout.split("\n")
    print("pre-batch line 2 equals git HEAD line 2:",blk[1]==head[1])
