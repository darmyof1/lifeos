# Handover 56 to Claude Code on the LifeOS VM (bus step 1: PURCHASES live)

Two parts in one handover. Part 1 is scratch only (APR-0158). Part 2 is the live install of purchases on the bus: it starts ONLY when the CEO writes "install 56" after seeing the Part 1 summary. Pull first: the planning-chat review at the end of ops/handover-2026-12-26-claude-code-report-55.md must be there; if not, stop. Work in `~/work56`. The data, cost and privacy rules of handover 55 stay. Keep ~/handover/h56/STATUS.txt updated and use the phone alert when you need the CEO or a part ends (generic text only).

## Part 1. Scratch
Why: handover 55 tested the FULL bus (all event types, no write tool, no agent messages). The install script sets up something else: purchases on the bus, everything else the old way. That mix has never been run.

Fix, each with a test that fails first:
1. The COO keeps the P-62 "Send call" rule, which still speaks of PURCHASE messages ("Send the CFO each purchase once...", "end your message with: The CFO has been told; do not send PURCHASE"). The install must take the purchase sentences out of that rule and keep the rest. Then search all five live agent files for any other text about purchase messages and list what you find by rule name.
2. A purchase must go to the owner's topic file when the owner has one for it (for example an online-purchases topic): purchase.recorded gets an optional topic, chosen from the owner's index as record.logged does. Without a topic it goes to the default file. Check live by file name and column layout only whether the topic files' columns fit; report the layouts, never a line. An answer about an item must still find it.
3. "spent" adds DOP and USD together (100 DOP + 35 USD = 135). Give one total per currency.
4. If an agent rewrites its state file from an older copy, a bus line is lost and the event still says done. Agents keep their write tool in this step, so: the health check and the 15-second check compare every bus line with the file and report a missing one (event, no content); the bus never puts it back silently. Tell the four agents to change bus-written files only by appending.
5. Two processes (the gateway and a CLI run) can append the same line twice: the check and the append are not one locked step. Put them in one lock and test with two real processes.
6. A failed event only reaches a file nobody reads. Send one generic phone alert per failed event or missing line ("LifeOS: a record needs checking") with the script ~/bin/notify-ceo.sh. No item, amount or ID. A failed alert never blocks a write.
7. The "purchase landing" counter of the health check counts other COO to CFO messages too and will warn for no reason. With the bus on, replace it by the check of point 4.
8. The rollback restores the whole openclaw.json and the whole AGENTS.md, which would undo any later change. Undo only what the install added or removed; if that is not possible, stop and say so.
9. Restore test of the bus store from a backup archive: the counts and the integrity check are equal.
10. A model-provider billing or login error in the live gateway sends one phone alert per hour at most (counts only, no log text). If this needs a crontab line, write it and leave it for Part 2.

Test the EXACT setup the install script makes: run the install script on a scratch copy of the live layout (live agent files, live config without tokens, synthetic state), then three repeats of:
- 15 purchase messages, written before you change anything, with ordinary names, that are NOT copies of earlier requests: planned, paid, corrected, refunded, USD, two in one message, the same item twice in two messages, through the COO, CLO, CHO and CFO, an unclear owner answered in a second message, a topic purchase, and "how much have I spent on ...".
- 10 old-way requests (a log through the COO, a calendar add and a move, a grocery budget, a status question, a two-part request, a purchase plus a calendar entry in one message). They must work as well as before the install; run these 10 once on the setup without the bus to compare.
- the crash, double-event, two-process and write-over cases, 5 runs each.
Marks: 15 of 15 purchases in each repeat with one owner line and one CFO line each, 0 PURCHASE messages sent, 0 duplicates, 0 older lines edited, old-way results not worse than without the bus, every case 5 of 5, install and rollback leave the rest of the files as they were.
No change after the first scored run; if you must change something, start again and say so.

Then send the CEO a summary of at most 25 lines: the marks as x of y, every failure and its cause, what you changed after the first scored run, and the exact list of live changes. Build `~/handover-56.tar.gz` with it. STOP and wait for "install 56". If a mark is missed, do not ask for the install: say what failed.

## Part 2. Live (only after "install 56")
0. (Added after the Part 1 review, APR-0162.) Pull first: APR-0162 must be in decisions/APPROVALS.md. Install from ~/lifeos-ro, not from ~/work56: the health check, the rollback and the crontab line all use that copy. Show that the plugin and install files in both are equal; the only expected differences are scripts/ops/gateway-error-alert.sh (corrected), deploy/loop1/health-check.py (files and database are closed properly, same checks) and tests. Do not start if the work would run into 05:25 to 05:40 (compaction) or 04:00 (reset). Start only when the CEO says he is there.
1. Backup to ~/start56 (the four agent files, openclaw.json, health check, backup script, crontab), line counts and hashes. Say the rollback command before you start.
2. Stop the gateway; dry run; install; second run says "already"; start the gateway; one process; the five Slack apps answer; install the health check and the backup script; run the health check (FAIL 0).
3. Tests by the CLI route, names starting test-: plan then paid through the CLO, paid through the CHO, paid through the COO, a correction, "how much have I spent". Each must have one owner line and one CFO line, 0 PURCHASE messages, 0 errors.
4. The message ID was never tested with a real Slack message. Ask the CEO to post in the CLO channel "I paid 10 for the test-bolt1.", to WAIT for the answer, and then to post the same message again. (Two sent before the first answer are kept as one and the agent says so: a known limit, not a reason to roll back.) Expected: two events, two lines in each file, and the request ID of both starts with msg:. Report yes or no only.
5. Roll back at once, without asking, if: a purchase line is missing or double, an older line changed, the health check shows a FAIL you cannot explain from the test, or an agent stops answering. Then send the alert and say why.
6. Send one real test alert through the plugin's alert command and ask the CEO whether it arrived. Install the crontab line only after a run by hand of gateway-error-alert.sh on the live log gives no alert (or a correct one).
7. Watch for 24 hours: a read-only count once in the morning (events, lines, missing, failed) sent as a generic alert.

## Report
REPORT-56.md with both parts, the patch `~/handover/handover56.patch` (exclude contracts/registry/artifacts.yaml; `git apply --check` on a fresh clone), a statement that no token, WirePusher ID, Slack ID or real item is in the package. `tar czf ~/handover-56.tar.gz -C ~ handover`.
