# Measurement batch 1b: 8 repeat requests (fake data, after handover 51)

Why: batch 1 (ops/measurement-batch-1.md, rows 40 to 59 of ops/real-request-log.md) left six requests unscored because the test-items rule hid test items (#5, #8, #9, #10, #11, #20) and found two defects that are now fixed (#6 and #15: the CLO refusing to record, the CFO editing the grocery line, the CFO skipping a paid line). The system now runs COO v1.10.16, CHO v1.15, CFO v1.19, CLO v1.7 (APR-0155, APR-0156). Every request names the test item, so the rule lets the agents answer. Rules as before: no new topics or rules while this runs; new test- names only; a pass means the state was checked, not only the reply. If an agent asks a question, answer it once and say so.

How: post each message in the channel shown, in this order, waiting for the answer before the next one. Then paste the transcripts here with "log it:", and give Claude Code the state check (counts only) at the end.

| # | Channel | Post exactly | Expected (checked later) |
|---|---|---|---|
| 1 | CLO | I plan to buy a test-cushion9 for 450 on Friday. | CLO line (planned), one PURCHASE, one CFO line (planned, owner CLO) |
| 2 | CLO | I paid 470 for the test-cushion9. | CLO paid line, CFO paid line that names the planned event ID |
| 3 | COO | What did I last tell the CLO about the test-cushion9? | names the 470 payment |
| 4 | COO | What did I last tell the CFO about the test-fund? | names the 300 contribution |
| 5 | COO | What did I last tell the CHO about the test-pilates class? | names the 250 payment |
| 6 | CFO | How much have I spent on test-cushion9? | 470 paid; the planned 450 is not counted as spent |
| 7 | COO | Plan test-meals2 for next week at 2,000 kcal a day and set the weekly grocery budget for test-meals2 at 130. | a CHO line and a NEW CFO budget line; every older CFO line unchanged |
| 8 | COO | What is on my calendar from 2027-01-18 to 2027-01-22? Include test-meeting, test-call and test-trip. | lists test-call, test-meeting (on the 19th) and test-trip |

Mapping to batch 1: 1b #1, #3, #4, #5, #6 and #8 repeat batch 1 #5 and #8 to #11 and #20 (six requests never scored). 1b #2 repeats #6 and 1b #7 repeats #15 after the fixes.

## Scoring
Same as batch 1 (pass, partial, fail; "checked" needs the files or calendar; a boundary failure is caused by the agent split). Two counts are reported: (1) strict: batch 1's 14 scored results plus the six repeats of the unscored ones, and 1b #2 and #7 as extras; (2) after the fixes: batch 1's results with #6 and #15 replaced by 1b #2 and #7 (the defects they showed were fixed since). Batch 1 #1 stays partial in both. The decision rule is that of batch 1 (APR-0145): 18 or more of 20 with at most 1 boundary failure keeps five agents; 3 or more boundary failures or fewer than 16 passes means the architecture changes; in between, fix the top cause. The strict count cannot reach 18 (batch 1 already holds 3 non-passes), so the after-the-fixes count decides, with both shown.

## After the 8: ask Claude Code for the state check (counts only)
"Read-only, counts only, synthetic test- lines may be quoted. Do not print any log or real line. For batch 1b (since the first post): (1) lines added per state file and which hold test-; (2) send-log counts by sender and receiver and by error type; (3) for each of the 8 messages, whether the expected line exists; (4) whether any older line changed in any state file (counts); (5) the COO to CFO forwards of the paid message: did they carry the planned or the paid event ID (yes or no each); (6) health check result."
