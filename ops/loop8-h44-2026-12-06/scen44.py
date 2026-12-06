#!/usr/bin/env python3
"""scen44.py <scratch|live> <label> <agent> <sid> <msg> : one run via run44.py; prints the reply and the NEW journal lines.
Live: only new lines whose name holds "test-" are printed; every other new line is counted, never printed (real data)."""
import os,subprocess,sys,json
mode,label,agent,sid,msg=sys.argv[1:6]
H=os.path.expanduser("~")
j=(H+"/scratch37-44/ws/cos/state/calendar-journal.md" if mode=="scratch" else H+"/loop1/workspaces/cos/state/calendar-journal.md")
out=H+"/handover/h44/scenarios-"+mode; os.makedirs(out,exist_ok=True)
def lines(): return open(j,errors="replace").read().split("\n")
before=lines()
p=subprocess.run(["python3",H+"/handover/h44/run44.py",mode,agent,sid,msg,out+"/"+label+".json"],capture_output=True,text=True)
after=lines(); new=after[len(before)-1:] if len(after)>len(before) else []
new=[l for l in new if l.strip()]
shown=[l for l in new if mode=="scratch" or "test-" in l]
open(out+"/"+label+".journal-new.txt","w").write("\n".join(shown)+"\n")
open(out+"/"+label+".counts.json","w").write(json.dumps({"journal_lines_before":len([l for l in before if l.strip()]),"new_lines":len(new),"new_lines_with_test":len([l for l in new if "test-" in l]),"older_lines_changed":before[:-1]!=after[:len(before)-1]},indent=1))
print("==",label,agent,"|",msg); print(p.stdout.strip()[:700]); print("NEW LINES:",len(new),"(printed:",len(shown),")")
for l in shown: print("   ",l[:230])
