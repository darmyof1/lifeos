#!/usr/bin/env python3
"""scen48.py <scratch|live> <label> <agent> <sid> <msg> : one run via run48.py; counts of every state file and journal before and after; prints the reply
and the NEW lines (scratch: all new lines; live: only new lines holding "test-", the rest are counted, never printed)."""
import os,subprocess,sys,json,glob
mode,label,agent,sid,msg=sys.argv[1:6]
H=os.path.expanduser("~")
ws=(H+"/scratch37-48b/ws/" if mode=="scratch" else H+"/loop1/workspaces/")
out=H+"/handover/h48b/scenarios-"+mode; os.makedirs(out,exist_ok=True)
def snap():
    r={}
    for a in ("coo","cos","cho","cfo","clo"):
        for f in sorted(glob.glob(ws+a+"/state/*")):
            if os.path.isfile(f): r[a+"/"+os.path.basename(f)]=open(f,errors="replace").read().split("\n")
    return r
b=snap()
p=subprocess.run(["python3",H+"/handover/h48b/run48.py",mode,agent,sid,msg,out+"/"+label+".json"],capture_output=True,text=True)
a=snap(); new=[]; changed_old=[]
for k,v in a.items():
    ov=b.get(k,[])
    if v[:len(ov)-1 if ov and ov[-1]=="" else len(ov)]!=ov[:len(ov)-1 if ov and ov[-1]=="" else len(ov)]: changed_old.append(k)
    for l in v[max(len(ov)-1,0):]:
        if l.strip(): new.append((k,l))
shown=[(k,l) for k,l in new if mode=="scratch" or "test-" in l]
import re,collections
pairs=collections.Counter()
for k,l in new:
    m=re.search(r"\| send \| (\w+ -> \w+) \|[^|]*\| (\w+)",l)
    if "send-log" in k and m: pairs[m.group(1)+" "+m.group(2)]+=1
print("SENDS:",dict(pairs))
rep={k:(len([x for x in a.get(k,[]) if x.strip()])-len([x for x in b.get(k,[]) if x.strip()])) for k in a if len([x for x in a.get(k,[]) if x.strip()])!=len([x for x in b.get(k,[]) if x.strip()])}
open(out+"/"+label+".new-lines.txt","w").write("\n".join(k+" :: "+l for k,l in shown)+"\n")
open(out+"/"+label+".counts.json","w").write(json.dumps({"sends_by_pair":dict(pairs),"lines_added_per_file":rep,"files_with_changed_older_lines":changed_old,"new_lines":len(new),"new_lines_with_test":len([1 for k,l in new if 'test-' in l])},indent=1))
print("==",label,agent,"|",msg); print(p.stdout.strip()[:520]); print("ADDED:",rep,"| older lines changed in:",changed_old)
for k,l in shown: print("   ",k,"::",l[:200])
