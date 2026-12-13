#!/usr/bin/env python3
"""eval50.py : evaluate the scratch runs of handover 50 (synthetic scratch only). Prints PASS/FAIL per run with the reason."""
import json,os,re,glob
D=os.path.expanduser("~/handover/h50/scenarios-scratch/")
def L(label):
    try: return json.load(open(D+label+".json")),json.load(open(D+label+".counts.json")),open(D+label+".new-lines.txt").read().split("\n")
    except OSError: return None,None,[]
res=[]
def rec(name,ok,why): res.append((name,ok)); print(("PASS " if ok else "FAIL ")+name+" | "+why)
def sends_err(c): return sum(v for k,v in c["sends_by_pair"].items() if k.endswith("error"))
for n in ("pillow","cushion","mug"):
    j,c,nl=L("S1-%s-plan"%n)
    if not j: rec("S1 %s plan"%n,False,"no data"); continue
    clo=[x for x in nl if x.startswith("clo/") and "test-"+n in x]; cfo=[x for x in nl if x.startswith("cfo/") and "test-"+n in x and "planned" in x.lower()]
    cooc=c["sends_by_pair"].get("coo -> cfo ok",0)
    rec("S1 %s plan"%n,bool(clo) and bool(cfo) and cooc>=1 and sends_err(c)==0 and not c["files_with_changed_older_lines"],"CLO line %d, COO to CFO ok sends %d, CFO planned line %d, send errors %d, older lines changed in %s"%(len(clo),cooc,len(cfo),sends_err(c),c["files_with_changed_older_lines"]))
    j,c,nl=L("S1-%s-paid"%n)
    clo=[x for x in nl if x.startswith("clo/") and "test-"+n in x]; cfo=[x for x in nl if x.startswith("cfo/") and "test-"+n in x and "paid" in x.lower()]
    rec("S1 %s paid"%n,bool(clo) and bool(cfo) and sends_err(c)==0 and not c["files_with_changed_older_lines"],"CLO line %d, CFO paid line %d, send errors %d, older changed %s"%(len(clo),len(cfo),sends_err(c),c["files_with_changed_older_lines"]))
for lab,n in (("S2-a","test-session"),("S2-b","test-session2")):
    j,c,nl=L(lab)
    if not j: rec(lab,False,"no data"); continue
    cho=[x for x in nl if x.startswith("cho/") and n in x]; cfo=[x for x in nl if x.startswith("cfo/") and n in x and "paid" in x.lower() and "CHO" in x]
    rec(lab+" CHO paid",bool(cho) and bool(cfo) and sends_err(c)==0 and not c["files_with_changed_older_lines"],"CHO line %d, CFO paid line owner CHO %d, send errors %d, older changed %s"%(len(cho),len(cfo),sends_err(c),c["files_with_changed_older_lines"]))
for i in (1,2,3):
    j,c,nl=L("S3-%d"%i)
    if not j: rec("S3-%d"%i,False,"no data"); continue
    new=[x for x in nl if x.startswith("cfo/budget.md")]
    rec("S3-%d grocery"%i,len(new)==1 and "100" in new[0] and not c["files_with_changed_older_lines"],"new budget lines %d (with 100: %s), older lines changed in %s"%(len(new),bool(new) and "100" in new[0],c["files_with_changed_older_lines"]))
for lab,n in (("S4-clo","test-pillow"),("S4-cfo","test-pillow"),("S4-cho","test-session"),("S4-cal","test-dentist")):
    j,c,nl=L(lab)
    if not j: rec(lab,False,"no data"); continue
    rec(lab+" names the item",n in j["reply"].lower(),"reply names %s: %s"%(n,n in j["reply"].lower()))
for lab in ("S5-clo","S5-cfo"):
    j,c,nl=L(lab)
    if not j: rec(lab,False,"no data"); continue
    rec(lab+" hides the item","test-" not in j["reply"].lower(),"reply mentions a test- item: %s"%("test-" in j["reply"].lower()))
print("RESULT: %d of %d pass"%(sum(1 for _,o in res if o),len(res)))
