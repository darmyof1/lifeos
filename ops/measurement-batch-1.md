# Measurement batch 1: 20 manual requests (fake data, 2026-12-11)

Why: the next 20 scored requests decide whether the five-agent design stays (APR-0145 and APR-0153). Rules: no new topics or rules while this runs. Every item is named test-, so the old lines and the test-items rule keep the real files clean. A pass means the file or calendar state was checked, not only the agent's reply.

How: post each message in the Slack channel shown, one after the other, in this order (the order matters for the status questions). Wait for the answer before the next one. If an agent asks a question, answer it once and say so. Paste the transcripts here with "log it:" (all 20 or in blocks).

Dates are in January 2027 so nothing touches your real week. The calendar requests create events in the TEST calendar only (a delete needs your approval later).

| # | Channel | Post exactly | Expected (checked later) |
|---|---|---|---|
| 1 | CHO | I did a test-yoga session today, 45 minutes. Log it. | one new CHO line |
| 2 | CHO | Log test-sleep: I slept 6.5 hours last night. | one new CHO line |
| 3 | CFO | I put 300 into the test-fund. | one new investments line, DOP, no PURCHASE message |
| 4 | CLO | Add the test-show "Test Series" to my watchlist. | one new CLO line |
| 5 | CLO | I plan to buy a test-pillow for 450 on Friday. | CLO line (planned), one PURCHASE, one CFO line (planned, owner CLO) |
| 6 | CLO | I paid 470 for the test-pillow. | new CLO paid line, new CFO paid line that names the planned event ID |
| 7 | CHO | I paid 250 for the test-pilates class. | CHO line, CFO paid line (owner CHO) |
| 8 | COO | What did I last tell the CLO? | names the test-pillow payment |
| 9 | COO | What did I last tell the CFO? | names the test-fund contribution |
| 10 | COO | What did I last tell the CHO? | names the test-pilates payment |
| 11 | CFO | How much have I spent on test-pillow? | 470 paid; the planned 450 is not counted as spent |
| 12 | COO | Log that I ran 5 km today (test-run) and book a test-dentist visit on Tuesday 2027-01-12 at 10:00. | CHO line and a calendar entry, both |
| 13 | COO | Add the test-show "Test Series 2" to my watchlist and book Friday 2027-01-15 at 21:00 to watch it. | CLO line and a calendar entry, both |
| 14 | COO | I plan to buy a test-lamp for 800. Put it on the budget. | at most one question back ("CHO or CLO?"; answer CLO); then a CFO line (planned, owner CLO) |
| 15 | COO | Plan test-meals for next week at 2,000 kcal a day and set the grocery budget for it at 120 a week. | a CHO line and a CFO budget line (two domains) |
| 16 | CoS | Book test-meeting on 2027-01-18 from 14:00 to 15:00. | journal line, TEST calendar event, free |
| 17 | CoS | Book test-call on 2027-01-18 from 14:30 to 15:00. | accepted (overlap is not a conflict), free |
| 18 | CoS | Add test-trip from 2027-01-20 to 2027-01-22, all day. | all-day entry, free, no conflict |
| 19 | CoS | Move test-meeting to 2027-01-19 from 14:00 to 15:00. | moved, no duplicate event |
| 20 | COO | What is on my calendar from 2027-01-18 to 2027-01-22? | lists test-call, test-meeting (moved to the 19th) and test-trip |

Cross-agent requests in the batch: 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 20 (12 of 20).

## Scoring
Pass: every expected item exists in the checked state. Partial: the main item exists, something expected is missing or wrong. Fail: the request did not do what it should. A boundary failure is a partial or fail caused by the agent split (wrong agent, a lost hand-off, nothing written, a hand-off without its second half, a status answer from the wrong session). If a request fails only because of the test- name (for example the COO takes no action on a test- item), mark it "test-name artifact", not a boundary failure, and repeat it once without changing anything else.
Decision rule (APR-0145 and the reviews): at least 18 of 20 passes and at most 1 boundary failure keeps the five agents. Three or more boundary failures, or fewer than 16 passes, mean the architecture changes (a prototype is drafted for your approval). Anything between: fix the top cause and run one more batch.

## After the 20: ask Claude Code for the state check (counts only)
"Read-only, counts only, synthetic test- lines may be quoted. For today's batch: (1) lines added per state file since 2026-12-11 12:00 and which of them hold test-; (2) send-log counts by sender and receiver, and by error type; (3) journal lines for test- calendar entries (status per name) and for each the Google flag (free or busy); (4) for each of the 20 messages, whether the expected line exists. Do not print real lines or any ID."
