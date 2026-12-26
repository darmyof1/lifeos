# Handover 55 to Claude Code on the LifeOS VM (general bus, round 2: make it fit real use, SCRATCH ONLY)

Approved scope: APR-0158 (scratch only). Pull first: ops/handover-2026-12-25-claude-code-report-54.md and its planning-chat review must be there; if not, stop. Work in a fresh copy `~/work55`. All rules of handover 54 stay (nothing live changes, synthetic data only, never print or copy real state, logs, Slack IDs or real lines, under 0.05 USD per run and 1 USD per day, no night window for scratch, one test script per scratch gateway). Before you start, ask the CEO for every permission you will need. Keep ~/handover/h55/STATUS.txt updated: time, step, requests done and passed, cost, "WAITING FOR CEO: yes/no".
STOP RULES: anything that would touch the live system, a cost limit, or a point below that cannot work on OpenClaw 2026.10.5. A plain bug is not a stop.

## Part 1. Fix, each with a unit test that fails before the fix
1. Message ID made by the host. The ceo-ledger and send-log plugins already see each Slack message in the message_received hook. Find out whether a bus tool call can be tied to that message (for example by session key) and use that ID as the request ID. In scratch, feed the hook a fake message with a made-up ID. If it cannot be tied reliably, say so and fall back to: agent request ID plus amount, and `new` counts. Two messages in the same minute must be two purchases; a retry of the same message must stay one.
2. `new: true` has no effect when the request ID is the same: the duplicate key ignores it, and it ignores the amount. Fix both.
3. The 10-minute rule treats a second same-price purchase reported through another agent as a repeat. With item 1 in place, compare message IDs first. When code still treats a purchase as a repeat, the agent must tell the CEO so in its answer.
4. Ordinary names. Item search is exact and case-sensitive ("Groceries" is not found as "groceries"). Make it ignore case and extra spaces. When a name is not found, return the closest item names and let the agent choose or ask. Never add different items together silently.
5. Calendar: overlaps and the calendar view look only at the start day, so an event inside a busy three-day trip gives no conflict, and the trip is not listed when asked about its second day. Use the whole time range. All-day entries end at 00:00 of the day after the last day, as in the CoS file (also in the agent files).
6. Calendar default: only if the CEO's start message says so, an appointment without an end gets one hour, and the answer says it.
7. Old records. The live bus would start empty, so questions about earlier records would fail. Add a read-only search over the state files to bus_read (all agents' state files, matching lines only, marked "before the bus"). Old moved calendar entries have no moves= mark: list only the new time for them too.
8. Topic files. record.logged writes one file per chief, but chiefs keep topic files and a topic index. Add a topic field; code picks the file from the owner's index and never makes a path from the agent's words. An unknown topic returns the list of topics.
9. A calendar event cut by a crash after its line was written must be closed as done at the next start, without waking the CoS.
10. No agent may write a bus-owned file directly in the bus arm. Show by test that it is refused, or say what is missing.
11. Notices: write the send step for the CEO notice with the send function replaced by a recorder in scratch (no Slack message). One notice per failed event.

## Part 2. Test
A new expected file, written before the first run and not changed after:
- the 28 requests, with every test- name replaced by an ordinary made-up name (for example "blue cushion", "pilates class"), the same dates and amounts, and seeds marked as synthetic. This removes the test-name hiding from the result. Requests #8 to #10 and #20 stay worded as in batch 1.
- 12 new requests NOT shaped like the batch, written before you change any agent file: free wording, different capitals, two purchases in one message, a correction ("it was 480, not 470"), a refund, an amount in USD, a topic log, a question about an older record, an event inside a busy trip, an appointment without an end, a purchase with no clear owner, and a remark that must NOT be recorded.
Run the bus arm only, three repeats of all 40. Fresh state must mean fresh: also clear agent sessions and memory. In handover 54, B repeat 2 request 10 answered with an event from an earlier repeat; explain it.
Then the 9 hard cases, 5 runs each, plus 5 runs of item 9 above.
Pass marks: 0 lost, 0 duplicate lines, 0 older lines edited, a notice for every failure, at least 26 of 28 and at least 10 of 12 in each repeat, every hard case 5 of 5. If you change an agent file or code after a scored run, all repeats start again; say how many times that happened.

## Part 3. Prepare, do not install
An install script and a rollback script for the FIRST live step (purchases only) with a dry run, in the style of the other loop8 scripts: which agent rules leave, which tools are added, which files are backed up. Add the bus store to the backup and the health check in the patch. Run them against a scratch copy only. List what the CEO would have to approve.

## Report
REPORT-55.md: each fix with its test, a 40-request table by repeat, hard cases as x of y, causes of non-passes, cost and time, the Part 3 list, a statement that nothing live changed and that no token, ID or real item is in the package. Patch `~/handover/handover55.patch` (exclude contracts/registry/artifacts.yaml, `git apply --check` on a fresh clone). `tar czf ~/handover-55.tar.gz -C ~ handover`.
