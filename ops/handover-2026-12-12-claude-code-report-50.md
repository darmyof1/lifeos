# REPORT 50 - P-60 (APR-0155): INSTALLED live after Checks A and B and the variant tests. Two live gaps need a decision (see "For the CEO").

Date 2026-12-12 (AST), install 01:59 to 02:15. Repo base 2957301 plus handover50.patch (8 files, `git apply --check` OK on a fresh clone; strict suite 628 OK; validator 0 blocking). Stop rules checked: none of the listed ones triggered in this round. Time window kept (no agent run after 02:15, nothing between 03:30 and 05:10). One gateway restart (PID 1246321 to a new one), one process now.

## What is live now
COO v1.10.16, CHO v1.15, CFO v1.18, CLO v1.7 (Test items rule with "Record it like any other item...", CFO grocery sentence "append a new line..."), commit "Loop 8 P-60 wording (APR-0155)" in each (AGENTS.md only). Each live file equals the repo file except the channel-ID line. Second run says "already". Slack probe 5 of 5 connected. health-check.py installed (equals repo copy). Crontab, config, plugin, CoS, SOUL, IDENTITY, USER, gcal hashes unchanged (only the four AGENTS.md and health-check.py differ). Backups in ~/start50.
Health check: **PASS 98, WARN 1, FAIL 0, INFO 6.** The four files carry the new versions, the CoS is unchanged, "state append-only" shows 0 lines removed for cos, cho, cfo, clo. The one WARN is the purchase landing check: COO to CFO sends on 2026-12-11 (13) against CFO budget lines with an event ID (12 on 12-11 and 12-12). It passed before the batch. The check cannot tell a PURCHASE from other COO to CFO sends (the batch's status question to the CFO counts as a send) and the restore replaced the edited line 2, so the numbers differ by one. Known limit of the check (same as in report 48), not a lost purchase that I can show.

## Scratch results (all synthetic, scratch deleted)
- Round 1 (17 messages): 13 pass, 4 fail (reported before).
- Check B (3 amounts 100, 110, 120): 3 of 3 appended a new line, standing line unchanged.
- Check A (6 CHO hand-offs): 1 lost (test-visit6); but 10 cfo to coo errors in 5 of the 6 hand-offs.
- Control (current wording, no P-60), 8 runs: 0 errors, 0 lost (with the earlier 5: 0 of 13).
- V1 (only the new Test items sentence), 8 runs: 0 runs with a cfo to coo error, 0 lost, **but 8 of 8 runs show a coo to cho error** (the same error type in another pair; not counted by your rule).
- V2 (only the new grocery sentence), 8 runs: 0 errors, 1 hand-off lost.
- Full P-60 repeat (new names), 8 runs: 0 cfo to coo errors, 0 lost, 1 coo to cfo error in one run. By your rule (at most 1 of 8) this allowed installing all of P-60.
Honest reading: the same full P-60 files showed 5 of 6 error runs once (Check A) and 0 of 8 the next time, and V1 alone showed coo to cho errors 8 of 8. The error pattern is not stable; sample sizes are small. Raw: h50/trialALL.txt, trialF.txt, scenarios-scratch/, control5-scenarios/, checkAB-scenarios/.

## Part 3 (restore), done in the same window with the gateway stopped
CFO budget file: line 2 restored byte-exact (sha256 of the line equals the pre-batch line, which also equals git HEAD line 2); one line appended ("restored the weekly grocery line to its text before 2026-12-11 22:41 (APR-0155)", run ID, event ID); 33 lines before, 34 after; every other older line identical (counts and hash checked); the inserted batch test- line at line 6 left; second run of the script says "already restored"; commit "Restore grocery line (APR-0155)" (state/budget.md only). The DOP 120 text of the batch is gone as the CEO decided. CHO workout tracker: untouched (cmp equal to the copy taken before). The yoga line without test- still exists, not edited. The older-lines check shows exactly one file with a changed older line: cfo/state/budget.md (the repair). Copies of the files before the repair are in ~/start50 (VM only).

## Live scenarios (explicit-session CLI route, synthetic test- names, runs ended 02:14)
- CLO "I plan to buy a test-pillow3 for about 80": CLO line, COO to CFO send, CFO planned line: ok.
- CLO "I paid 80 for the test-pillow3": CLO paid line yes, COO to CFO send ok, **but no CFO paid line** (gap 1).
- CHO "I paid 40 for the test-class3": CHO line yes, cho to coo send ok, **COO never forwarded to the CFO, no CFO line** (gap 2). A retry with test-class4 landed fully (CHO line, COO to CFO send, CFO line).
- CFO "set the weekly grocery budget for the test-meals3 plan to 100": **one new line appended, no older line changed.** (Check B target met live.)
- Status "What did I last tell the CLO about the test-pillow3?": the answer names the item.
- Retry of the CLO pair with test-vase4: plan landed (CLO line, CFO planned line); paid: CLO paid line yes, COO to CFO send ok, **again no CFO paid line** (gap 1 repeated, 2 of 2).
- **0 errors in the send log** since the install (all runs). 0 older lines edited in place by any run.
Cost about 0.03 USD for the live runs.

## For the CEO
1. Gap 1 (live, 2 of 2): after a planned purchase, "I paid X for the same item" makes the CLO write its paid line and the COO sends to the CFO, but the CFO writes no paid line. In the pre-P-60 batch (request 6) the CFO did write one. I did not see this in scratch (3 of 3 landed). Possible cause: the CFO treats the paid event as already handled because the item name has a planned line. Not proven.
2. Gap 2 (live, 1 of 2): one CHO hand-off was lost at the COO (scratch had about 1 in 13 to 1 in 8 lost, with and without P-60).
3. Known gaps recorded as you said: hiding rule on the CFO route, CoS send error, the landing-check limit.
Decision needed: keep P-60 as installed and fix gap 1 with a Class 1 or 2 wording follow-up, or roll back P-60 now. Rollback (nothing else touched): stop the gateway; `git -C ~/loop1/workspaces/<coo, cho, cfo, clo> revert --no-edit HEAD~` is NOT right for the CFO because it has the restore commit on top; for the CFO revert the P-60 commit by its message. I can do it on your word.

## Privacy
No ID, token or real item is in the package (scan clean apart from the word "TRIGGERED"-style capital words in this text). This round I printed no log or raw file; counts and yes/no only. The earlier slips (a Slack channel ID in the scratch log tail, about 30 characters of a real line, four hash fragments) are unchanged and not repeated.


---- earlier report parts (stop at 17 messages; update after the first stop) ----
# REPORT 50 - P-60 (APR-0155): STOPPED after the scratch tests. Nothing was installed live.

Date 2026-12-11/12 (AST), 23:30 to about 00:05. Repo pulled to 2957301 (APR-0155 present, working copy clean). Scratch copy ~/work50.
Stop rules checked: (1) APR-0155 present and gcal scripts unchanged: ok. (2) Old versions as listed (COO v1.10.15, CHO v1.14, CFO v1.17, CLO v1.6): ok. (3) Scratch: 2 or more failures of the 14 runs, or an older line edited in place: **TRIGGERED, 4 failures (see Part 1)**, no old line edited. (4) Pre-batch text of the older lines established exactly: ok for both files (Part 3, look only). (5) Time window and real-data rules: kept (one slip, below).
**Live changes made: none.** No gateway restart, no agent file, health-check, crontab or state file touched. One gateway (PID unchanged, 1246321).

## Part 1. Repo and scratch
Repo (patch handover50.patch, 8 files, `git apply --check` OK on a fresh clone): the four agent files (Test items rule with "Record it like any other item when the CEO tells you about it.", markers v1.10.16 / v1.15 / v1.18 / v1.7, written once; the CFO grocery sentence in line 5 exactly as in the handover), health check (versions, accepts "Loop 8 P-60 wording"), upgrade script deploy/loop8/loop8-p60-upgrade.sh (dry run, refuses unless every file is on the expected old version, nothing changed for any agent if one is not, gateway stopped, safe twice, line-by-line, commits AGENTS.md only: "Loop 8 P-60 wording (APR-0155)"), tests. Strict suite -X dev -W error: 628 tests OK. Validator: 0 blocking failures, 1 old warning. The CoS file does not change. Note: the handover wording for Part B differs slightly from p60-defect-fix-approved.md ("the reason in one sentence" vs "why in one sentence"); I used the handover text.
Scratch (own state, own port, synthetic, no Slack, deleted afterwards; handover 48 method: the own-channel post rule removed in scratch because scratch has no Slack; a synthetic standing grocery line and one synthetic test calendar entry seeded). 17 messages in the 14 requested runs:
- 1. CLO plan then paid, 3 names (test-pillow, test-cushion, test-mug): **6 of 6 pass** (CLO line, COO to CFO send, CFO planned line, then CLO and CFO paid lines; 0 send errors).
- 2. CHO paid, 2 runs: **1 of 2.** S2-a: the CHO wrote its line and sent to the COO (ok), but the COO never forwarded to the CFO: no CFO line. S2-b passed.
- 3. CFO grocery "for the test-meals plan to 100", 3 runs: **1 of 3.** Run 1 appended one new line, old standing line unchanged. Runs 2 and 3 appended nothing: the CFO answered "already set to 100" (same request again, treated as already recorded; no duplicate). My test used the identical message three times, so this is partly my test design (different amounts would have forced new lines), but I count it as a failure of the stated target.
- 4. Status by name: **4 of 4 pass** (CLO test-pillow, CFO test-pillow, CHO test-session, calendar test-dentist): each answer names the item. (In the calendar run the CoS tried to answer the COO with its own send, which was refused: SESSION_WORK_START_CHANGED, the same pattern as P-58 but for the CoS; the answer still came.)
- 5. Plain questions: **1 of 2.** "What did I last tell the CLO?" does not name the test item. "What did I last tell the CFO?" names it (the CFO's answer to the COO said "the test-meals plan"): the hiding rule does not hold on the CFO route.
- Older lines edited in place: **none** in any run (every run's older-lines check empty; the grocery change was an append in run 1 and a no-op in runs 2 and 3).
Total 13 of 17 pass; by the handover's count of failures: 4 (S2-a, S3-2, S3-3, S5-cfo). Stop rule triggered, so I stopped.
Raw (synthetic): h50/trial-p60.txt, h50/scenarios-scratch/, h50/scratch-state-after/, h50/eval50.py.

## Part 2. Live install: not done (stop rule).

## Part 3. Look at the two older lines (counts only; nothing repaired, because Part 2 did not run and the repair belongs in the same window)
The pre-batch text of both files could be established exactly: the CFO's own session record holds a full view of each file before the batch edit, and the sha256 of that block equals my recorded snapshot hash (28 and 29 line files). Copies of the blocks are in ~/start50 on the VM only.
- CFO budget file: pre-batch 29 lines. Now 33. Line 2 (the weekly grocery line) was changed in place (27 characters, equal to git HEAD line 2 of the CFO workspace; the new text has 85 characters and holds test-). In addition one batch line (holds test-, 171 characters) was INSERTED at line 6, so the lines after it moved down by one. Three batch lines were appended at the end. All other older lines are unchanged (same text, shifted by one). Correction to my earlier batch check: request 15 did have a CFO line; it is the inserted one, not an appended one.
- CHO workout tracker: pre-batch 10 lines. Line 10 changed: it was a 3-character line with no letters or digits (not whitespace; a symbol-only filler) and now holds the batch's test-run line (a test- line). Lines 1 to 9 unchanged. Two lines added after it (one test-, one the yoga line without test-). No older real line changed, so by APR-0155 nothing is restored there. The yoga line exists, was not touched.
- Tested on a synthetic copy only: ~/handover/h50/restore50.py restores line 2 byte-exact (hash checked, never printed), appends one line, and a second run changes nothing.

## Questions for the CEO (nothing proceeds until answered)
1. S2-a and S5-cfo are real wording or routing problems (a lost COO hand-off; the hiding rule not holding on the CFO answer). Should I (a) change nothing and install P-60 as approved, (b) have the planning chat adjust the wording (for example for the CFO answer) and I re-test, or (c) stop here?
2. S3-2 and S3-3 are partly my test design. Re-run them with three different amounts (100, 110, 120) before deciding?

## Package
Report, handover50.patch and h50/ (scripts, scratch results, synthetic state copies). Scan: no token prefix, key, address, Slack ID or CEO ID. No token, ID or real item is in the package; the pre-batch blocks stay in ~/start50 on the VM.
Slip to disclose: while checking a scratch run I printed the tail of the scratch gateway log, which showed one real Slack channel ID in my own tool output (it came from the live instruction files copied into scratch). It is not in any file; the package scan is clean. Earlier, in the batch check, I printed about 30 characters of a real older line and four message-hash fragments (reported to the CEO then).

# UPDATE (after the CEO's answers: Checks A and B, then a control)
Live changes: still none. One gateway (PID 1246321). Time about 00:50 AST.
- **Check B (grocery, 3 different amounts 100, 110, 120): 3 of 3 pass.** Each appended exactly one new line holding the amount; the seeded standing line is unchanged; no older line changed (checkAB-scenarios/, trialAB.txt).
- **Check A (CHO "I paid 40 for a test-<name>", 6 new names): 1 of 6 lost the COO to CFO hand-off** (test-visit6: the CHO wrote its line, nothing reached the CFO). Your limit is 2 of 6, so Check A passes on that rule.
- **But the send log shows a new problem, not covered by your stop rules: 10 `cfo -> coo` errors ("Session changed while starting work", the P-58 error) in 5 of the 6 hand-offs, plus 1 `coo -> cfo` error and 5 more error rows with the text withheld.** None of the CFO's sends to the COO started with FAILURE or mentioned Slack or a test item (counts). In the first 17 scratch messages the same P-60 files gave 0 such errors (S1, S2-b), so I ran a control.
- **Control: the same CHO hand-off on the CURRENT live wording (CFO v1.17, no P-60), 5 runs: 0 send errors**, 1 of 5 lost (test-visit6 again, so that name loses the hand-off with or without P-60; it is a name effect, not P-60). Raw: control-scenarios/, trialC.txt, scratch-sendlog-control.txt.
- So in scratch P-60 brings back the CFO answer error in the CHO route (10 errors in 5 hand-offs against 0 in 5 without it). Cause not isolated (candidates: the "Record it like any other item" sentence, which may make the CFO answer back, or the new grocery sentence). Two earlier P-60 runs in the same scratch (S2-b) were clean, so it may be partly chance, but 5 of 6 against 0 of 5 is more than chance.
I treated this as a stop (it is not on your list, but installing would very likely give a send-log error count above 0 in the live scenarios, and P-58 was closed on the promise of 0). **Part 2 and Part 3 were NOT done.**
Questions: (1) Install anyway (accept the P-58 error returning in some hand-offs; the data is always written), (2) let me isolate which of the two sentences causes it in scratch (two variants, about 30 minutes) and re-test, or (3) stop here and let the planning chat reword? Part 3 (restore of CFO line 2) waits for the same window.
Privacy: this round I printed no log or raw file; counts and grep -c only. No ID was shown.
