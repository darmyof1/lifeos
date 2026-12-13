#!/usr/bin/env python3
"""restore50.py <budget file> <prebatch block file> <run id> [--dry-run] : APR-0155 part C. Restores line 2 of the CFO budget file to the exact pre-batch text
(taken from the hash-verified block in <prebatch block file>), then appends ONE new line saying so. Prints counts and yes/no only, never a line."""
import hashlib,sys,os,subprocess,datetime
f,pre,run=sys.argv[1:4]; dry="--dry-run" in sys.argv
sha=lambda b:hashlib.sha256(b).hexdigest()
cur=open(f,"rb").read().split(b"\n")
blk=open(pre,"rb").read().split(b"\n")
old2=blk[1]
ws=os.path.dirname(os.path.dirname(os.path.abspath(f)))
head=subprocess.run(["git","-C",ws,"show","HEAD:state/"+os.path.basename(f)],capture_output=True).stdout.split(b"\n") if os.path.isdir(os.path.join(ws,".git")) else None
n=len(cur)-1 if cur[-1]==b"" else len(cur)
print("lines before:",n,"| line 2 now differs from the pre-batch text:",cur[1]!=old2,"| pre-batch line 2 equals git HEAD line 2:",(head is not None and head[1]==old2))
if cur[1]==old2: print("line 2 already restored: nothing to do"); sys.exit(0)
if head is not None and head[1]!=old2: print("STOP: pre-batch line 2 does not equal git"); sys.exit(3)
new=list(cur); new[1]=old2
today=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-4))).strftime("%Y-%m-%d")
add=("%s | Restored the weekly grocery line to its text before 2026-12-11 22:41 (APR-0155) | run: %s | event: %s-cfo-01"%(today,run,run)).encode()
if new[-1]==b"": new=new[:-1]+[add,b""]
else: new=new+[add]
changed=[i+1 for i in range(n) if cur[i]!=new[i]]
print("lines after:",len(new)-1 if new[-1]==b"" else len(new),"| older lines changed by the repair:",len(changed),"at",changed,"| appended lines: 1")
if dry: print("dry run: nothing written"); sys.exit(0)
open(f,"wb").write(b"\n".join(new))
chk=open(f,"rb").read().split(b"\n")
print("after write: line 2 sha equals pre-batch line 2:",sha(chk[1])==sha(old2),"| other older lines identical to before:",all(chk[i]==cur[i] for i in range(n) if i!=1),"| last line is the appended line:",chk[-2]==add if chk[-1]==b"" else chk[-1]==add)
