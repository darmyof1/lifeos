#!/usr/bin/env python3
"""evalV.py <label> <n> : per run: hand-off landed (COO to CFO ok send and a CFO line with the name), cfo to coo error present, counts only."""
import json,os,sys
D=os.path.expanduser("~/handover/h50/scenarios-scratch/")
L=sys.argv[1]; N=int(sys.argv[2]); W="ring sock glove scarf belt vase jar tray".split()
err=lost=0; done=0
for i in range(1,N+1):
    try:
        c=json.load(open(D+"%s-%d.counts.json"%(L,i))); nl=open(D+"%s-%d.new-lines.txt"%(L,i)).read().split("\n")
    except OSError: print(L,i,"no data"); continue
    done+=1; s=c["sends_by_pair"]
    e=s.get("cfo -> coo error",0); ok=s.get("coo -> cfo ok",0)>=1 and any(x.startswith("cfo/") and "test-%s%d"%(W[i-1],i) in x for x in nl)
    err+=e>0; lost+=not ok
    print(L,i,"| landed",ok,"| cfo->coo errors",e,"| other errors",sum(v for k,v in s.items() if k.endswith("error") and k!="cfo -> coo error"),"| older lines changed",c["files_with_changed_older_lines"])
print("RESULT",L,": runs",done,"| runs with a cfo->coo error:",err,"| hand-offs lost:",lost)
