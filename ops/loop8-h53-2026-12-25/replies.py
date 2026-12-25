import re, json, os, sys
arm = sys.argv[1]
H = os.path.expanduser("~"); S = H + "/scratch37-53" + arm
exec(open(H + "/handover/h53/diag.py").read().split('d = H + "/loop1/workspaces/clo/state/"')[0].replace('"file:%s/loop1/state/agents/%s/agent/openclaw-agent.sqlite?mode=ro" % (H, agent)', '"file:%s/gw/agents/%s/agent/openclaw-agent.sqlite?mode=ro" % (S, agent)'))
for k, evs in events("coo").items():
    for i, (at, e) in enumerate(evs):
        m = msg(e)
        if m and m.get("role") == "user" and re.search(r"test-(hazel|inlet|jade)10", text(m)) and "Inter-session" not in text(m):
            tools = []; said = ""
            for at2, e2 in evs[i + 1:]:
                m2 = msg(e2)
                if m2 and m2.get("role") == "user": break
                if m2 and m2.get("role") == "assistant":
                    for nm, a in calls(m2): tools.append(nm + (":" + ",".join(sorted(set(re.findall(r"agent:\w+", json.dumps(a))))) if "sessions_send" in json.dumps(a) + nm else ""))
                    if text(m2).strip(): said = text(m2)
            print("USER:", text(m)[-70:].replace("\n", " "), "\n  tools:", tools, "\n  reply:", said[:420].replace("\n", " "))
