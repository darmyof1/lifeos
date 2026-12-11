#!/usr/bin/env python3
"""scenF.py : scenario F on scratch files (synthetic). Uses purchase_landing_status from the repo health-check.py on copies of the scratch send log and budget file."""
import ast,datetime,glob,os,sys,tempfile,shutil
HC=os.path.expanduser("~/work48/deploy/loop1/health-check.py")
tree=ast.parse(open(HC).read()); ns={}
exec(compile(ast.Module(body=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="purchase_landing_status"],type_ignores=[]),HC,"exec"),ns)
f=ns["purchase_landing_status"]
S=os.path.expanduser("~/scratch37-48/ws/")
sl=[];[sl.extend(open(p,errors="replace").read().split("\n")) for p in glob.glob(S+"coo/state/send-log-*.md")]
bl=open(S+"cfo/state/budget.md",errors="replace").read().split("\n")
today=datetime.date.today()
print("scratch as it is now:",*f(sl,bl,today))
extra="%s 03:00 | send | coo -> cfo | none | ok"%today.isoformat()
print("scratch plus 20 synthetic COO sends that have no CFO line:",*f(sl+[extra]*20,bl,today))
