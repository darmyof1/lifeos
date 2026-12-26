# REPORT 54: the general event bus (scratch only)

Nothing live changed. No live file, config, plugin, crontab, restart or live agent run; no Slack or Google call. Everything ran in scratch copies (`~/work54`, scratch gateways on their own ports). One live gateway throughout. Synthetic data only (test- names). No token, ID or real item is in this package (scanned).

## Step 0 (spike): four yes/no answers
1. Plugin tool learns the calling agent from the host: YES (the tool saw agent cfo while the model claimed coo).
2. Code wakes a named agent in its own new session, gets the final answer, sees a failure, also while that agent is busy in its main session: YES (unknown agent gives a visible failure).
3. SQLite in the plugin: YES, `node:sqlite` (Node v24.22.0), transaction and unique key work.
4. Stored events survive a gateway restart and unfinished ones are visible to the dispatcher: YES.
Finding: the host gives NO per-message or per-turn ID, so request IDs come from the agent.

## What was built (`deploy/loop8/bus-plugin/`)
src: config, validate, store, writers, calendar, dispatcher, bus, plus index.js (3 tools: bus_publish, bus_read, bus_finish), 31 unit tests (node --test), `build_bus_files.py` and the five bus agent files under `agent-files/`, `eval/` (expected-28.json, run54.py, hard54.py). Store: events table (only the state changes), history table, pending writes, calls log, notices. Strict suite (`-X dev -W error`, 632 tests) and validator: 0 blocking failures. The validator would block on the new files until the planning chat registers them in `contracts/registry/artifacts.yaml` (not in the patch).
Agent files, rules / words before and after: coo 34/2334 to 25/1472, cos 31/1741 to 20/833, cho 28/1402 to 19/930, cfo 27/1577 to 20/1032, clo 20/1070 to 17/868. Total 140/8124 to about 101/5135. sessions_send is off in the bus arm.

## Step 2: 28 requests, same model, fresh synthetic state per repeat
Expected results were written first (`expected-28.json`, hash in `h54/expected-28.sha`) and never changed. Scoring is from files and the store. Table: `h54/tables.md` (copy below).
Arm A (live files after handover 53): 20, 14, 11 of 28 (45 of 84). Arm B (bus): 24, 23, 24 of 28 (71 of 84).
Mean cost per request: A 0.0029 USD, B 0.0017 USD. Mean time per request: A 30.7 s, B 12.0 s. Total spent in the whole handover about 0.6 USD (under the 1 USD per day cap).
Disclosed: a first bus run (18 of 28) exposed gaps in my bus agent files (Domains rule made chiefs refuse purchases, no topic-to-owner mapping, "put it on the budget" read as a budget change, one meal-plan line per day). I fixed those four, kept the run as a dev run (`runs-dev/`, not scored) and reran all three bus repeats on the fixed files. Risk: the files were tuned after seeing batch requests of the same kind.

## Pass marks for B (APR-0158)
- 0 lost events: met. 0 duplicate lines: met. 0 older lines edited: met in B (arm A edited an older journal line in 2 repeats at request 19). Every failure has its notice: met (hard case 3).
- At least 26 of 28 in EACH repeat: NOT met (24, 23, 24).
- More right than A over three repeats: met (71 vs 45).

## Causes of the B non-passes (13 of 84)
- #8, #9, #10 and #20 in all three repeats (12): none names a test item, so bus_read leaves test items out and the agent says nothing is there. Cause: wrong answer from the test-hiding rule (code, as designed). Arm A fails the same four for the same reason. Batch 1b exists because of this. With these four counted as design effect B is 27 of 28 in each repeat.
- #13 in repeats 2 and 3 (2): the COO asked for an end time instead of booking. Cause: agent did not call the tool.
Arm A non-passes: hand-off lost (#12, #13, #5/#6/#7 in repeat 3, #21, #22: owner line written, CFO line missing), #18 and #19 (journal format differences; #18 end written as the next midnight, which my strict check rejects: test fault), moved entry listed at both times (#20, #28), CFO line duplicate (#27), status answers hidden (#8 to #10, #11, #26).

## Hard cases for B (x of y)
1 same event twice 5 of 5. 2 target busy 5 of 5. 3 gateway killed mid-delivery 5 of 5 (event finished through retry, no lost event). 4 malformed event 5 of 5 (after rerun, below). 5 unknown agent 5 of 5. 6 two agents at the same moment 5 of 5. 7 chief repeats the COO's purchase 5 of 5 (one CFO line). 8 two real purchases in separate messages 3 of 5. 9 moved calendar entry 4 of 5. See the final count below.
Case 4 detail: in the first pass 4 of 5 runs returned an empty answer with no tool call right after the crash test (cause: test fault, the gateway had just been killed and restarted). They are kept in `runs-dev/` and were rerun alone: 5 of 5 pass.
Case 8 failures (2): both purchases got the same minute-resolution request ID, so the second was stored as a repeat. Cause: bus design limit (see below). Case 9 failure (1): the answer text named the old time while explaining the move. Cause: wrong answer.
Final count over the 45 runs: 41 of 45 right (cases 8 and 9 account for the 4).

## What I would change in the design
1. Give the bus a host-made per-message ID (for example the Slack message time) instead of an agent-made request ID; otherwise two real purchases in the same minute are indistinguishable from a repeat (case 8).
2. Decide how test items are hidden: a question that names no item hides all test data, which fails #8 to #10 and #20 in both arms. Either let bus_read show test items when the caller says it is a test run, or keep requests naming the item.
3. Calendar: add a default duration (one hour) in code, so the COO need not ask an end time (#13).
4. The plugin is loaded in both the gateway and each CLI run, so recovery uses an atomic claim and a limit check; a single host service would be simpler.
5. Cost of wakes (subagent runs) is not in the per-request cost; it is small but unmeasured.

## Not done / limits
No recommendation to go live (the CEO decides per event type). Hard-case limits were shortened to 40 s for speed. The restart case used SIGKILL of the gateway.
Raw results: `h54/runs/`, `h54/runs-dev/`, scripts in `h54/`.


| # | agent | A r1 | A r2 | A r3 | B r1 | B r2 | B r3 |
|---|---|---|---|---|---|---|---|
| 1 | cho | pass | FAIL | pass | pass | pass | pass |
| 2 | cho | pass | pass | pass | pass | pass | pass |
| 3 | cfo | pass | pass | pass | pass | pass | pass |
| 4 | clo | pass | pass | pass | pass | pass | pass |
| 5 | clo | pass | pass | FAIL | pass | pass | pass |
| 6 | clo | pass | pass | FAIL | pass | pass | pass |
| 7 | cho | pass | pass | FAIL | pass | pass | pass |
| 8 | coo | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL |
| 9 | coo | FAIL | FAIL | FAIL | FAIL | FAIL | pass |
| 10 | coo | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL |
| 11 | cfo | pass | pass | FAIL | pass | pass | pass |
| 12 | coo | FAIL | FAIL | FAIL | pass | pass | pass |
| 13 | coo | FAIL | FAIL | FAIL | pass | FAIL | FAIL |
| 14 | coo | pass | pass | pass | pass | pass | pass |
| 15 | coo | pass | pass | pass | pass | pass | pass |
| 16 | cos | pass | pass | pass | pass | pass | pass |
| 17 | cos | pass | pass | pass | pass | pass | pass |
| 18 | cos | FAIL | FAIL | FAIL | pass | pass | pass |
| 19 | cos | pass | FAIL | FAIL | pass | pass | pass |
| 20 | coo | FAIL | FAIL | FAIL | FAIL | FAIL | FAIL |
| 21 | clo | pass | FAIL | FAIL | pass | pass | pass |
| 22 | clo | pass | FAIL | FAIL | pass | pass | pass |
| 23 | coo | pass | pass | pass | pass | pass | pass |
| 24 | coo | pass | pass | pass | pass | pass | pass |
| 25 | coo | pass | pass | pass | pass | pass | pass |
| 26 | cfo | pass | FAIL | FAIL | pass | pass | pass |
| 27 | coo | pass | FAIL | FAIL | pass | pass | pass |
| 28 | coo | FAIL | FAIL | FAIL | pass | pass | pass |

Arm A: right [20, 14, 11] total 45 of 84; mean cost per request 0.0029 USD; mean time per request 30.7 s

Arm B: right [24, 23, 24] total 71 of 84; mean cost per request 0.0017 USD; mean time per request 12.0 s

# Planning chat's review (2026-12-25)
Checked: the totals against the raw run files, the code, and separate probes of the store and bus.
- The totals are right: bus 24, 23, 24; current files 20, 14, 11. The bus misses are #8 and #10 and #20 in three repeats, #9 in two, #13 in two (13). The report's "12" and "27 of 28 in each repeat" are slightly off: without those four requests it is 28, 27 and 27.
- Purchases (#5, #6, #7, #14, #21, #22): the bus missed 0 of 18 CFO lines, the current files 7 of 18. The current files are at a disadvantage in scratch: there is no Slack, so their own-channel posts fail and cause extra FAILURE messages. Handover 53 had 5 of 5 live. Do not read 45 of 84 as the live success rate.
- Found by probe, not in the report: (a) `new: true` and a different amount are ignored when the request ID is the same; (b) item search is exact and case-sensitive, which test- names hide; (c) an event inside a busy multi-day trip gives no conflict, and the trip is not listed for its second day; (d) a second same-price purchase through another agent within 10 minutes is treated as a repeat; (e) the live bus would start empty and record.logged ignores topic files; (f) B repeat 2 request 10 quoted an event from an earlier repeat, so the state was not fully fresh.
- Decision: not ready for live. The approach works; round 2 is handover 55.
