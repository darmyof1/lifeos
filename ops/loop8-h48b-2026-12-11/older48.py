#!/usr/bin/env python3
"""older48.py <before> <after> : for each file in <before> (lines, sha, name), the first N lines of the file now must hash to the same sha. Counts only."""
import hashlib,os,sys
H=os.path.expanduser("~/loop1/workspaces/")
bad=0; n=0; added=0
for l in open(sys.argv[1]):
    c,sha,name=l.split()
    c=int(c); n+=1
    try: lines=open(H+name,"rb").read().split(b"\n")
    except OSError: print("MISSING",name); bad+=1; continue
    # wc -l counts newline characters: the first c lines are the first c newline-terminated lines
    head=b"\n".join(lines[:c])+b"\n" if c else b""
    cur=sum(1 for _ in open(H+name,"rb"))
    added+=max(0,cur-c)
    if hashlib.sha256(head).hexdigest()!=sha: print("OLDER LINES CHANGED:",name); bad+=1
print("files checked",n,"older lines changed in",bad,"files; lines added in all files",added)
sys.exit(1 if bad else 0)
