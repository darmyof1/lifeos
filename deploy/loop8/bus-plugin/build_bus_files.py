#!/usr/bin/env python3
"""Builds the bus-arm agent files (scratch only, APR-0158) from agent-files/: drops the messaging rules named in design/event-bus.md section 7
and adds one short section on the three tools. Usage: python3 build_bus_files.py [repo-root]  -> writes agent-files/<role>/AGENTS.md next to this script and prints the counts."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROLES = {"coo": "executive/coo", "cos": "executive/cos", "cho": "department/cho", "cfo": "department/cfo", "clo": "department/clo"}
DROP = [r"- Message other agents only with sessions_send", r"- Every change you write carries the run ID and event ID", r"- Every change you write carries", r"- Every cross-agent message that changes something real",
        r"- Own-channel post", r"- Every change that touches something real is posted once", r"- Failures", r"- Waiting \(", r"- One answer \(", r"- Late replies \(", r"- Answer once \(",
        r"- Replaces step 4", r"- Acknowledgement errors", r"- Reply by answering", r"- Handoff call", r"- Handoff details", r"- Confirmed reports only", r"- Purchases \(", r"- Send call", r"- Test items", r"- Status questions \(", r"- Lifestyle requests",
        r"- Privacy \(APR-0086", r"- Privacy mark", r"- Journal append only", r"- Overlaps", r"- Non-blocking by default", r"- If you start a change and were given no event ID", r"- Calendar entries you ask the CoS for are normal privacy",
        r"- Ask the CoS for a calendar entry only", r"- Diet or meal plan change: send to the COO", r"- Calendar add or move: send to the CoS", r"- You decide calendar adds for health and send them", r"- You are the event dispatcher",
        r"- You never write calendar entries", r"- When the CoS reports a calendar add", r"- Reply to the COO with the old amount", r"- When the COO forwards a diet or meal plan change", r"- A budget change is a real change: it is shown to the CEO"]
DROP_SECTIONS = ["## You may send to", "## Who needs to know (Loop 1)", "## Finishing a request", "## Writing an entry", "## Naming (mandate)"]
COMMON = """- Tools: bus_publish (send one event), bus_read (look things up), bus_finish (close an event that was sent to you). You message no other agent in any other way.
- Say a thing is recorded only when bus_publish returned ok true and state done. If it returned ok false, say "not recorded" and what the tool said; do not retry with changed values unless the error tells you what to correct. If it returned tell_ceo, say that sentence to the CEO in your answer.
- Names: bus_read finds items ignoring capitals and extra spaces. If it says found false, it lists the closest names: ask the CEO which one he means, and never add different items together.
- Older records from before the bus: bus_read with view search and q (the words). Say they are from before the bus. When a name or a question finds nothing in the events, always try view search before you say you cannot find it.
- A remark, a mood or a question that holds nothing to record is answered in words only; record nothing.
- Test items (names starting test-) are hidden by bus_read unless you name the item or set include_tests."""
CAL = """- A calendar entry: type calendar.requested with title, start (YYYY-MM-DD HH:MM) and end. An appointment with a start and no end: leave end out; code uses one hour, and you tell the CEO "I used one hour" (the result note says so). Whole days: all_day true with start and end as the first and the LAST day (YYYY-MM-DD, end is the last day itself, for 20 to 22 January send 2027-01-20 and 2027-01-22); code ends them at 00:00 of the next day. To move an entry: bus_read view calendar with title, then publish with moves set to that event_id. block busy only when the CEO's own words say busy or blocking (put them in ceo_words). If the result has conflict, tell the CEO what it overlaps and the proposal. Deletes are not done on the bus: tell the CEO a delete needs his approval and follow the delete rules below.
"""
PUR = """- Purchases: type purchase.recorded with item, status, amount, currency, owner clo or cho. status planned (a plan to buy, even if the CEO says 'put it on the budget'), paid, corrected (the CEO fixes the amount of something already paid: give the new amount) or refunded (money came back). Keep the currency the CEO said (35 USD stays USD; none given is DOP). Two purchases in one message are two bus_publish calls. A chief told about a purchase directly is its owner (clo for the CLO, cho for the CHO) and does not ask, unless the item clearly belongs to the other chief. If the owner is not clear, ask the CEO once "CHO or CLO?" and record nothing before he answers.
"""
SECTIONS = {
 "coo": """## Event bus (instruction set bus-2)
- You are the CEO's front door; code delivers. The host ties each CEO message to its ID; you may leave request_id out.
- Whose file: shows, trips, hobbies, pets, home, vehicles and e-commerce are owner clo; sleep, workouts, food and supplements are owner cho; funds, savings and budgets are owner cfo.
""" + PUR + """- A log, watchlist item, health fact or investment: bus_publish type record.logged with owner (cho, clo or cfo), item, note (and amount), and topic when the owner keeps a topic file (the error lists the topics). A weekly budget: type budget.set (item, amount, currency, reason). A plan to buy is a purchase, not a budget.set.
""" + CAL + """- A request that needs a chief's own work (a meal plan): bus_publish type question.asked to that chief with the full request; the chief records ONE line for it and answers.
- What did the CEO last tell an agent: bus_read view told with that agent (and item when he names one). It lists what he told that agent directly and what he told you for that agent's area. Answer from its first entry; an event an agent sent on to another agent is not in it.
- Status questions: bus_read (item, agent, or view spent for money, view calendar for the calendar, view search for older records). Answer only from what it returns; spent counts paid only (a correction replaces the amount, a refund takes it off).
""" + COMMON,
 "cos": """## Event bus (instruction set bus-2)
- When the CEO asks you directly for a calendar entry, bus_publish type calendar.requested.
""" + CAL + """- When the bus wakes you for a conflict, the conflict line is already written: answer in plain words with the nearest free slot of the same length, then bus_finish.
""" + COMMON,
 "cho": """## Event bus (instruction set bus-2)
- A purchase the CEO tells you directly is yours to record, even though money belongs to the CFO: publish purchase.recorded. This replaces the Domains rule for purchases; code writes the CFO line.
""" + PUR + """- Facts the CEO tells you directly (sleep, workouts, a plan): bus_publish record.logged (owner cho, item, note, and topic when it belongs in a topic file such as workouts; the error lists the topics). One call, one line, for the whole plan, never one per day. Calendar entries: calendar.requested.
- When the bus wakes you with an event, do the work in your domain, publish ONE record.logged, and close the event with bus_finish. If the plan changes the grocery budget, say so in your answer; the COO publishes budget changes.
""" + CAL.split("\n")[0] + "\n" + COMMON,
 "cfo": """## Event bus (instruction set bus-2)
- A purchase the CEO tells you directly is yours to record, even though money belongs to the CFO: publish purchase.recorded. This replaces the Domains rule for purchases; code writes the CFO line.
""" + PUR + """- Investments and budgets the CEO tells you directly: bus_publish record.logged (owner cfo, item = the fund, note, amount, currency) or budget.set. Never edit an old line.
- How much was spent on an item: bus_read view spent with the item. Paid counts, planned does not; a correction replaces the amount, a refund takes it off.
- When the bus wakes you with an event, answer it in plain words and close it with bus_finish.
""" + COMMON,
 "clo": """## Event bus (instruction set bus-2)
- A purchase the CEO tells you directly is yours to record, even though money belongs to the CFO: publish purchase.recorded. This replaces the Domains rule for purchases; code writes the CFO line.
""" + PUR + """- Shows and lifestyle facts the CEO tells you directly: bus_publish record.logged (owner clo, item, note, and topic when it belongs in a topic file; the error lists the topics). Calendar entries: calendar.requested.
- When the bus wakes you with an event, do the work in your domain, publish the result, and close the event with bus_finish.
""" + COMMON,
}
def words(t): return len(t.split())
def build(role, text):
    out, skip = [], False
    for l in text.split("\n"):
        if l.startswith("## "):
            skip = l.strip() in DROP_SECTIONS
            if skip: continue
        if skip: continue
        if any(re.match(p, l) for p in DROP): continue
        out.append(l)
    s = "\n".join(out)
    s = re.sub(r"\n{3,}", "\n\n", s).rstrip("\n")
    # the bus section goes right before the shared rules heading
    m = re.search(r"^## (Loop 1 rules|Rules)", s, re.M)
    sec = SECTIONS[role].rstrip("\n")
    s = (s[:m.start()] + sec + "\n\n" + s[m.start():]) if m else s + "\n\n" + sec
    return s.rstrip("\n") + "\n"
if __name__ == "__main__":
    rows = []
    for role, rel in ROLES.items():
        src = open(os.path.join(ROOT, "agent-files", rel, "AGENTS.md"), encoding="utf-8").read()
        new = build(role, src)
        d = os.path.join(HERE, "agent-files", role); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "AGENTS.md"), "w", encoding="utf-8").write(new)
        rules = lambda t: sum(1 for l in t.split("\n") if l.startswith("- "))
        rows.append((role, rules(src), rules(new), words(src), words(new)))
    print("agent | rules before | rules after | words before | words after")
    for r in rows: print("%s | %d | %d | %d | %d" % r)
    print("total | %d | %d | %d | %d" % tuple(sum(x[i] for x in rows) for i in (1, 2, 3, 4)))
