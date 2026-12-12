#!/usr/bin/env python3
"""read_sends.py <agent> : synthetic SCRATCH sessions only; prints each sessions_send call (target agent only, no session IDs) and the first words of the message."""
import sqlite3,json,re,sys,os
c=sqlite3.connect("file:"+os.path.expanduser("~/scratch37-48b/gw/agents/%s/agent/openclaw-agent.sqlite"%sys.argv[1])+"?mode=ro",uri=True)
seen=[]
for (t,) in c.execute("select name from sqlite_master where type='table'").fetchall():
    for row in c.execute('select * from "%s"'%t):
        for v in row:
            if isinstance(v,str) and v.startswith("{") and '"role"' in v and "sessions_send" in v:
                try: d=json.loads(v)
                except Exception: continue
                m=d.get("message",d)
                if m.get("role")!="assistant" or not isinstance(m.get("content"),list): continue
                for p in m["content"]:
                    if isinstance(p,dict) and p.get("type") in ("toolCall","tool_use"):
                        a=json.dumps(p.get("arguments") or p.get("input"))
                        if "sessions_send" in a or p.get("name")=="sessions_send":
                            a=re.sub(r"\b[CUTWD][A-Z0-9]{8,11}\b","<slack-id>",a); a=re.sub(r"agent:([a-z]+):[A-Za-z0-9:_.\-]+",r"agent:\1:<s>",a)
                            if a not in seen: seen.append(a); print(a[:330])
