# Handover 54 to Claude Code on the LifeOS VM (the general bus: spike, build and test, SCRATCH ONLY)

Same Claude Code as handovers 1 to 53. Approved by the CEO on 2026-12-25 03:12 (APR-0158) for scratch only. The design is design/event-bus.md: read it in full first; this handover only adds how to build and test it. Start only after handover 53 is finished, packaged and the CEO says "start 54". Pull first (expect "APR-0158" to "APR-0160" near the end of decisions/APPROVALS.md; if not, stop). If the pull complains about modified gcal scripts, compare them byte for byte with the repo copies first and stop if they differ.
Scratch copy `~/work54`, own state folder, own port, no Slack, no Google call (the push job runs with --dry-run only). NOTHING live changes: no live file, config, plugin, crontab, restart or live agent run.
Return ONE patch `~/handover/handover54.patch` (git add -A; git diff --cached --binary; exclude contracts/registry/artifacts.yaml; `git apply --check` on a fresh clone) and `~/handover-54.tar.gz`.

## Rules
- Synthetic data only. Never print or copy real state, journal, calendar or Slack content, a gateway log, a log tail, a Slack ID, a message hash or any part of a real line. Counts and yes or no for anything from the live system.
- The night time window does not apply to scratch runs (APR-0160). Only one test script runs at a time: check that no other is waiting or running before you start one (in handover 53 two ran together). Under 0.05 USD per run and 1 USD per day: spread the runs over days if needed and say how much was spent.
- STOP RULES: stop and ask the CEO if a Step 0 point fails, if a cost limit is near, if anything would touch the live system, or if a test result needs a change of the design. Do not decide to go on yourself. A plain bug in your own code is not a stop: fix it, add a test and go on.
- Work through Steps 0, 1 and 2 without asking between them unless a stop rule triggers.

## Step 0. Spike (small throwaway plugin, OpenClaw 2026.10.5)
Answer each with yes or no and the evidence:
1. Does a plugin tool learn from the host which agent called it (not from the model's own fields)?
2. Can code wake a named agent in its own new session per event, get the final answer, and see a failure? Name the mechanism. Does this still work while that agent is busy in its main session?
3. Does SQLite work inside the plugin (which module, which Node version), with a transaction and a unique key?
4. Do stored events survive a gateway restart, and does the dispatcher pick up unfinished ones?
If 1, 3 or 4 is no, stop. If 2 is no, stop and list what else could wake an agent.

## Step 1. Build
A plugin deploy/loop8/bus-plugin/ (small modules, unit tests beside them):
- Store: one event table, never edited except the status, plus a history table with every status change. Code makes the event ID. A repeat is recognised by request ID, type, item and status (planned or paid), so the same event sent twice is stored once and returns the first result. Two real purchases of the same item in two requests are two events.
- Tools: bus_publish, bus_read, bus_finish, as in the design. "from" is set by code. Errors are short and say what to correct. bus_read leaves test items out unless the caller names one or asks for them.
- Writers: append only; owner line and CFO line both land or neither does; after writing, read the file back and only then report done. If a crash leaves one of two lines, the next start completes it without a duplicate.
- Calendar: check overlaps with the rules the CoS file has today (non-blocking by default, block=busy only on the CEO's own words), append the journal line in today's format, code adds the privacy mark. A conflict wakes the CoS. Deletes are refused and keep today's approval path.
- Dispatcher: wake, retry at most twice, time limit per event, then failed with one notice due to the CEO (in scratch: a row, no message sent).
- Refused by code: card-like and token-like values, unknown agent, unknown type, a write the sender may not request (design section 6).
- Scratch copies of the five agent files for the bus arm: remove the messaging rules named in design section 7, add one short section on the three tools. sessions_send is off in the bus arm. Report the rule and word counts before and after.
The strict suite with -X dev -W error and the validator must pass. Do not change agent-files/ in the patch: put the bus versions under deploy/loop8/bus-plugin/agent-files/.

## Step 2. Test
Two arms, same model, same requests, fresh synthetic state per repeat: A = the agent files and config that are live after handover 53; B = the bus.
1. The 28 requests of ops/measurement-batch-1.md (20) and ops/measurement-batch-1b.md (8), in order, three repeats per arm. Send each to the agent the file names. Seed what a request needs (for example the older calendar entries), the same in both arms. Judge status questions against the seeded facts. Write the expected result of all 28 into a file BEFORE the first run and do not change it afterwards.
2. Hard cases for B, no fewer than 5 each: the same event twice; the target agent busy; a gateway restart in the middle of a delivery; a malformed event; an unknown agent; two agents publishing at the same moment; a chief repeating a purchase that the COO already published (one CFO line); two real purchases of the same item in separate CEO messages (two CFO lines); a moved calendar entry (a calendar answer lists only the new time).
Score from the files and the store, not from the agent's words. For each non-pass give one cause: agent did not call the tool, wrong fields, bus fault, writer fault, wrong answer, or test fault.

Pass marks for B (APR-0158): 0 lost events, 0 duplicate lines, 0 older lines edited, every failure has its notice, at least 26 of 28 right in EACH of the three repeats, and more right than A over the three repeats.

## Report (REPORT-54.md)
Step 0 answers; what was built (files, lines of code, tests); a table of 28 requests by arm and repeat; the hard cases as x of y; causes of non-passes; time and cost per request for both arms; what you would change in the design; a plain statement that nothing live changed and that no token, ID or real item is in the package. Raw synthetic results in ~/handover/h54/. `tar czf ~/handover-54.tar.gz -C ~ handover`. No recommendation to go live: the CEO decides that later, per event type.
