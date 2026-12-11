# P-59 draft: fix the known defects before the next measurement (DRAFT, not approved)

Status: for the CEO's yes. Nothing is installed. The wording below is exact; the version marker "v<version>" is written by the install script as the new version of each file (no "vv").

Why: three independent reviews (2026-12-10) and our own records agree on one thing: before the next 20 real requests are scored, the known defects must be gone, because otherwise the score measures the defects. This is one approval and one handover (handover 48), not four.

## Part A. The stale "synthetic" lines (six lines in five files)
Today the COO, CoS, CHO and CLO files say "All data in Loop 1 (or 7) is synthetic. Do not ask the CEO for personal information." and the CFO file says "All amounts in Loop 7 are synthetic. If a message looks like real account data, stop and tell the CEO to keep it out of the chat." (APR-0052, a Loop 1 exception). The CEO now gives real data, so these lines contradict reality and the CFO line tells it to refuse real amounts.
Change: remove those lines and put this one rule in the same place in each of the five files:
"- Real data (instruction set v<version>): the CEO's information is real. Keep it inside the CEO's own Slack channels and your own workspace; never copy it into a repo or a test, and send it only where your allow-list lets you. Ask only for what the request needs. Never ask for a password, card number or account number; if a message holds one, tell the CEO to leave it out."
Also: each agent's USER.md still holds the invented test persona ("Alex Test", with invented workouts and diet). Choice 1 below.

## Part B. P-58, the false failure on every PURCHASE hand-off
Seen in handover 46: the CFO writes its line, then its own send back to the COO fails (SESSION_WORK_START_CHANGED), and in one test the COO told the CEO about it as a failure. Probable cause (not proven): the CFO rule says "Reply to the COO in one sentence" and the CFO also sends one with sessions_send, while the reply is already returned to the COO.
Candidate change (CFO, the last sentence of the purchase rule): replace "Reply to the COO in one sentence." with "Answer in your normal reply; do not use sessions_send to answer the COO."
Handover 48 first finds the cause in scratch and tries this wording. If it works, it goes live as written. If scratch shows it does not work, Claude Code returns the wording that did work and the planning chat asks the CEO once more before anything goes live.

## Part C. The owner column
The CFO sometimes writes the persona name as the owner of an item. The COO and CFO purchase rules say "who owns the item". Change both to "which chief owns the item (CLO or CHO), never a person's name". The persona in USER.md is the other source (Part A, choice 1).

## Part D. Test lines in the real files (CFO budget 4, CFO investments 1, CLO lifestyle 2, CHO health plan 1, plus older test lines)
Choice 2 below. The rule for the recommended choice, one new last rule in the COO, CHO, CFO and CLO:
"- Test items (instruction set v<version>): an item whose name starts with test- is a test. Leave it out of every total, list and answer unless the CEO asks for test items by name. Never edit or delete it."

## Part E. A check that a purchase really landed
Handover 46 proved the hand-off in scratch and in a few live tests; nothing checks it in daily use. Add to the health check, counts only: for the last 7 days, how many PURCHASE messages the COO sent to the CFO (from the send log) and how many lines with a PURCHASE event ID the CFO's budget file holds; WARN when a sent message has no line. No content is printed.

## Part F. A lighter change process (proposal for the CEO, used from the next change)
Class 1: a typo or a clarification inside an already approved rule: one line in a change log, one check, no new approval.
Class 2: a change of behaviour (a rule, a topic, a routing): the CEO approves the behaviour once; one numbered package covers a coherent group of related changes; scratch test before the CEO is asked to approve the exact wording; one live run; one short report.
Class 3: security, privacy, identity, money, deletes, the real calendar, state migration: explicit approval of the exact change, scratch with negative tests, backup and rollback, live test with controlled data, evidence review.
Handover 48 itself is Class 2 for Parts A to E.

## Part G. The scratch experiment the CEO asked for ("let's try it")
Handover 49, after 48 is live, scratch only (no live change, no Slack, synthetic data): one main agent that calls the specialists as sub-agents and gets their results back (OpenClaw sessions_spawn with an allow-list), in one Slack-less run. Compare with today's peer messages on the same three scenarios: (1) a purchase that must reach the CFO, (2) a compound request (log something and book something), (3) a status question about an item typed to another agent. Report: does OpenClaw 2026.10.5 support it, how many steps and model calls each way, what failed, and whether a result always comes back to the caller. It is only a measurement; no decision on architecture is made from it alone.

## Versions
COO v1.10.14 to v1.10.15, CoS v1.11.1 to v1.11.2, CHO v1.13 to v1.14, CFO v1.15 to v1.16, CLO v1.5 to v1.6. One gateway restart for 48. No config, allow-list, plugin or crontab change.

## Choices for the CEO
1. USER.md: (a) replace the invented persona in all five agents with a neutral file: "The CEO. Time zone AST (UTC-4). Currency DOP. No name is stored; real details are added by the CEO on the VM only (P-55)" (recommended); or (b) leave the persona.
2. Test lines: (a) leave every old line as it is and add the Part D rule (recommended; the files stay append-only); (b) also ask each chief to append a "void" line for each test line; (c) remove the test lines once, by a script with a backup, with your OK on the exact list of counts.
3. Part E (the landing check in the health check): yes or no.
4. Part F (the three change classes): yes or no.
5. Part G (the scratch experiment as handover 49): yes or no.
