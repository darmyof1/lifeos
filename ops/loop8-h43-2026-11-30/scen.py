#!/usr/bin/env python3
"""scen.py <scratch|live> <label> <agent> <sid> <msg> : one run via run43.py plus file/line counts of the agent's state dir before and after (names and counts only)."""
import os,subprocess,sys,json
mode,label,agent,sid,msg=sys.argv[1:6]
H=os.path.expanduser("~")
ws=(H+"/scratch37-43/ws/" if mode=="scratch" else H+"/loop1/workspaces/")
out=H+"/handover/h43/scenarios-"+mode
os.makedirs(out,exist_ok=True)
def counts(a):
    if a=="coo":
        r={}
        for x in ("coo","cho","cfo","clo","cos"):
            for k,v in counts1(x).items(): r[x+"/"+k]=v
        return r
    return counts1(a)
def counts1(a):
    d=ws+a+"/state"; r={}
    if not os.path.isdir(d): return r
    for f in sorted(os.listdir(d)):
        if f.startswith("send-log-"): r["send-log-*"]=r.get("send-log-*",0)+sum(1 for _ in open(d+"/"+f,errors="replace")); continue
        r[f]=sum(1 for _ in open(d+"/"+f,errors="replace"))
    return r
before=counts(agent)
p=subprocess.run(["python3",H+"/handover/h43/run43.py",mode,agent,sid,msg,out+"/"+label+".json"],capture_output=True,text=True)
after=counts(agent)
diff={k:(before.get(k,0),after.get(k,0)) for k in set(before)|set(after) if before.get(k,0)!=after.get(k,0)}
open(out+"/"+label+".counts.json","w").write(json.dumps({"files_before":len(before),"files_after":len(after),"changed":diff},indent=1))
print("==",label,agent,"|",msg); print(p.stdout.strip()[:900]); print("CHANGED:",diff)
