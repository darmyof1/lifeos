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
- Say a thing is recorded only when bus_publish returned ok true and state done. If it returned ok false or a state other than done, say "not recorded" and what the tool said; do not retry with changed values unless the error tells you what to correct.
- Test items (names starting test-) are hidden by bus_read unless you name the item or set include_tests."""
SECTIONS = {
 "coo": """## Event bus (instruction set bus-1)
- You are the CEO's front door; code delivers. For each CEO message make one request ID (the run ID of your Run IDs rule) and use it as request_id on every event of that message.
- Whose file: shows, trips, hobbies, pets, home, vehicles and e-commerce are owner clo; sleep, workouts, food and supplements are owner cho; funds, savings and budgets are owner cfo.
- A plan to buy something with an amount is a purchase (status planned), even when the CEO says 'put it on the budget'; a payment is status paid. Use budget.set only for a weekly budget amount.
- A purchase the CEO tells you (planned or paid, amount, currency): bus_publish type purchase.recorded with item, status, amount, currency, owner clo or cho (ask once "CHO or CLO?" only if you cannot tell). Code writes the owner line and the CFO line together.
- A log, watchlist item, health fact or investment: bus_publish type record.logged with owner (cho, clo or cfo), item, note (and amount). A weekly budget: type budget.set (item, amount, currency, reason).
- A calendar entry: type calendar.requested with title, start and end as YYYY-MM-DD HH:MM (all day: 00:00 to 23:59 of the last day). To move one: bus_read view calendar with title, then publish with moves set to that event_id. Set block busy with ceo_words only when the CEO's own words say busy or blocking. Deletes are not done on the bus: tell the CEO a delete needs his approval and follow the delete rules below.
- A request that needs a chief's own work (a meal plan): bus_publish type question.asked to that chief with the full request; the chief records the result and answers.
- Status questions: bus_read (item, agent, or view spent for money, or view calendar for the calendar). Answer only from what it returns; spent counts paid only.
""" + COMMON,
 "cos": """## Event bus (instruction set bus-1)
- When the CEO asks you directly for a calendar entry, bus_publish type calendar.requested (title, start and end as YYYY-MM-DD HH:MM; all day: 00:00 to 23:59 of the last day; to move one, bus_read view calendar with the title and publish with moves set to its event_id). Code checks overlaps, writes the journal line and marks privacy.
- When the bus wakes you for a conflict, the conflict line is already written: answer in plain words with the nearest free slot of the same length, then bus_finish.
- Deletes: follow the delete rules below; the bus refuses deletes.
""" + COMMON,
 "cho": """## Event bus (instruction set bus-1)
- A purchase the CEO tells you directly is yours to record, even though money belongs to the CFO: publish purchase.recorded. This replaces the Domains rule for purchases; code writes the CFO line.
- When the CEO tells you something directly (a sleep or workout fact, a purchase, a plan), bus_publish with a request_id like cho-YYYYMMDD-HHMM: record.logged (owner cho, item, note) for facts; purchase.recorded (owner cho, status planned or paid, amount, currency) for purchases; calendar.requested for calendar entries.
- When the bus wakes you with an event, do the work in your domain (for example write the meal plan), publish ONE record.logged (owner cho) for the whole plan, one line, never one per day, and close the event with bus_finish. If the plan changes the grocery budget, say so in your answer; the COO publishes budget changes.
""" + COMMON,
 "cfo": """## Event bus (instruction set bus-1)
- A purchase the CEO tells you directly is yours to record, even though money belongs to the CFO: publish purchase.recorded. This replaces the Domains rule for purchases; code writes the CFO line.
- When the CEO tells you something directly (an investment contribution, a budget), bus_publish with a request_id like cfo-YYYYMMDD-HHMM: record.logged (owner cfo, item = the fund, note, amount, currency) or budget.set. Never edit an old line.
- How much was spent on an item: bus_read view spent with the item. Paid counts, planned does not. Purchases from other agents arrive as events and are written by code.
- When the bus wakes you with an event, answer it in plain words and close it with bus_finish.
""" + COMMON,
 "clo": """## Event bus (instruction set bus-1)
- A purchase the CEO tells you directly is yours to record, even though money belongs to the CFO: publish purchase.recorded. This replaces the Domains rule for purchases; code writes the CFO line.
- When the CEO tells you something directly, bus_publish with a request_id like clo-YYYYMMDD-HHMM: record.logged (owner clo, item, note) for shows and lifestyle facts; purchase.recorded (owner clo, status planned or paid, amount, currency) for a purchase; calendar.requested when he asks for a calendar entry. Code writes your line and the CFO line together and links a payment to its plan.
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
