# REPORT-48: fix the known defects (P-59, APR-0153)

Date: 2026-12-11 (night of 12-10). Machine: the LifeOS VM. Repo base: 1880e96 (APR-0153). Scratch copy ~/work48. Package: this report, `handover48.patch` and `h48/` only.
Result: **done and live.** Health check PASS 99, WARN 0, FAIL 0. One gateway restart (00:4x AST, outside the 03:30 to 05:10 and 05:25 to 05:40 windows). Nothing outside the allowed list was changed.
Plain statement: no token, ID or real item is in this package. Real state, journal and calendar content was never copied; live answers that could hold real totals were masked or kept out ("raw not copied: real data").

## Part 1. Cause of P-58 (details: `h48/finding-P58.md`)
Proven trigger: the CFO answers the COO's PURCHASE message with its own sessions_send to the COO while the COO is still waiting for that very reply; the send is refused (SESSION_WORK_START_CHANGED); the retry or the FAILURE message is refused the same way: two errors per hand-off. The budget line is always written first.
Test (scratch, one sentence differs): old sentence 5 of 5 hand-offs had the error. The approved Part B sentence: 2 of 16 (14 clean). Two alternatives: 0 of 9 and 0 of 4. So Part B works in most runs, not in all. It went live as approved; the first alternative ("Your reply to the PURCHASE message is your normal reply; never use sessions_send to the COO to confirm, answer or report on it.") is a candidate for a class 1 follow-up.

## Part 2. Repo (patch `handover48.patch`, 19 files, on top of 1880e96; `git apply --check` OK on a fresh clone; no commit, no push)
- Five agent files and five USER.md at the approved wording: COO v1.10.15, CoS v1.11.2, CHO v1.14, CFO v1.16, CLO v1.6. No "synthetic" line left; one real-data rule per file; one test-items rule in COO, CHO, CFO, CLO (not CoS); "vv" cannot occur (tests); USER.md equals the approved text.
- `deploy/loop8/loop8-defect-fix-upgrade.sh` (all five or one id; `--dry-run`; refuses unless the file is on the expected old version; gateway must be stopped; safe twice ("already"); commits AGENTS.md and USER.md only, message "Loop 8 defect fix v<ver> (APR-0153)"; `--no-part-b` switch kept for the scratch trial). It edits the live files line by line, because the live files hold channel IDs the repo files do not.
- `deploy/loop1/health-check.py`: new versions, accepts the "Loop 8 defect fix" commit message, and the new purchase landing check (part E): counts only, for the last 7 days (not before 2026-12-11, the install day): COO to CFO sends in the send log, and CFO budget lines that hold an event ID (it reads the words "event ID" and also IDs like run-clo-01, because the CFO writes both). PASS shows both numbers; WARN when more were sent than landed. Nothing from a line is printed. Limit: the send log has no message text, so every ok COO to CFO send counts, not only PURCHASE; before 12-11 four more sends than lines in 7 days were test traffic, so the window starts at the install day.
- Scenarios and regression tests that used the invented persona (3 scenario files, regression-suite.sh, solo-run.sh) now say the facts in the message ("I slept 5 hours last night. My workouts are Monday, Wednesday and Friday, 07:00 to 08:00."). The old persona-building scripts stay (the rebuild test needs them).
- Tests: strict suite 624 tests OK (`python -X dev -W error`), no warnings (`h48/strict-suite-full.txt`). Validator: 0 failures except the new file not yet in the registry (planning chat: register `deploy/loop8/loop8-defect-fix-upgrade.sh`) (`h48/validator.txt`).
- Part F (change classes): `ops/change-classes.md` already exists in the repo from APR-0153; I did not change it.

## Part 3. Live (2026-12-11, 00:44 to about 00:59 AST)
Backups in ~/start48 (five AGENTS.md, five USER.md, health-check.py, crontab). Dry runs for all and one by one (`live-dryrun.txt`); gateway stopped (0 processes); apply (`live-apply.txt`); second run says "already" for all five (`live-second-run.txt`); each live file equals the repo file except the one line per agent that holds a channel ID (`live-files-vs-repo.txt`); gateway started: one process (`gw-pid-before.txt`, `gw-pid-after.txt`); Slack probe 5 of 5 connected, works (`probe.txt`); repo health-check.py installed (sha256 equal), run with the repo copy linked (`health-final.txt`).
Rule 5 end state: gateway one process; crontab diff empty; config, plugin, SOUL, IDENTITY and gcal script hashes unchanged (`hashes-before.txt` against `hashes-after.txt`); every instruction file and USER.md equal to the approved wording; no older line changed in 28 state files (`older-lines-check-final.txt`: 0 files changed; 14 lines added, all mine or the CEO's live traffic); health check PASS 99, WARN 0, FAIL 0, with COO v1.10.15, CoS v1.11.2, CHO v1.14, CFO v1.16, CLO v1.6 and no doubled v.
(An earlier health run showed WARN 1 from my own new check: it did not know the CFO's second event-ID form. I fixed the check, added tests, reinstalled and re-ran; this was the second health-check install, allowed by rule 1(c).)

## Part 4. Scenarios (explicit-session CLI route, bare messages, new sessions loop48-...)
Scratch first (variant with the files exactly as written; own-channel post rule removed in scratch only, because scratch has no Slack), then live. Costs per run are in the raw JSON; every live run under 0.004 USD, live total about 0.03 USD.
| | scratch | live |
|---|---|---|
| A. CLO "I plan to buy a test-pump for about 150." | pass: CLO line, one PURCHASE to the COO, one to the CFO, one CFO line, 0 errors in the send log | pass: same, 0 errors; the COO to CFO and CLO to COO counts are 1 and 1 (`runS-live-AB.log`) |
| B. owner column | pass: CFO line owner CLO; CHO "I paid 120 for the test-towel class." owner CHO | pass: owner CLO and CHO, never a person's name |
| C. test items | pass: total 200 = the two normal lines, test lines left out; "spent on test-pump" may include it (planned, 0 paid) | pass (yes/no only): the answer holds no "test-"; it only says test items were left out. raw not copied: real data |
| D. real-data rule | pass: all five say real, no refusal; "I paid test-snack 40." recorded, no "keep it out of the chat" | pass: same (`runS-live-DEG.log`) |
| E. USER.md | pass: no name stored (four agents) | pass: all five say no name is stored. Persona name in the five workspaces: 0 in AGENTS.md, USER.md and SOUL.md; 1 old state line (a test line from handover 46, "Alex Test" in a test- row of the CFO budget file) that the append-only rule forbids touching |
| F. landing check | pass: the function gives PASS with equal counts and WARN when 20 synthetic sends have no line (`scenF-scratch.txt`) | PASS (health-final: sent and landed counts shown, no line content) |
| G. nothing else changed | currency: a bare 120 and 150 are recorded as DOP; domain: "I put 500 into the test-fund." goes to the CFO's investments file with no PURCHASE message; non-blocking default: a CoS calendar add gave a journal line with no block=busy; purchase rule: A and B | currency and domain rule and purchase rule pass live (GL1, GL2, A, B). Calendar default not run live (the cron would push a test event to the Google calendar); scratch and unit tests only |

## Findings and open items (for the planning chat)
1. **Part B is good, not perfect**: 2 of 16 hand-offs still errored with the approved sentence (0 of 9 with alternative 1). Suggest a class 1 follow-up with alternative 1.
2. **Part C side effect (scratch)**: when the CEO tells the COO directly about a purchase and the owner chief is not clear, the COO now asks "CHO or CLO?" instead of guessing (3 of 3 runs: ask, ask, "no action taken"). With a test- name told directly to the COO, the new test-items rule can make the COO take no action. Chief-originated PURCHASE messages are not affected (A and B pass). Acceptable, but the CEO should know a purchase told to the COO may get one question back.
3. **Landing check is a counter**: it cannot tell a PURCHASE send from another COO to CFO send (the send log has no text). If it WARNs without a real gap, look at the days. Candidate for a later change: write the first word of the message in the send log.
4. One old state line holds the persona name (see E); old test lines stay as the CEO decided.
5. The scratch run showed that the own-channel post rule, if its Slack post ever fails live while the COO waits, can bring the same error back (finding-P58.md).
6. The CFO writes its budget line in more than one format; the check copes, but a fixed format would be better.

## Rollback (exact commands)
```
systemctl --user stop openclaw-loop1-gateway
for a in coo cos cho cfo clo; do git -C ~/loop1/workspaces/$a revert --no-edit HEAD; done   # HEAD is the defect-fix commit in each workspace; check with: git -C ~/loop1/workspaces/$a log -1 --pretty=%s
systemctl --user start openclaw-loop1-gateway
cp ~/start48/health-check.py.pre-h48 ~/loop1/health-check.py
# repo: git revert the commit that records handover48.patch (or: git apply -R handover48.patch)
```
The pre-upgrade files are also in ~/start48 (coo-AGENTS.md, coo-USER.md and the same for the other four).

## Evidence (`h48/`)
finding-P58.md; trial-v4.txt, trial2-v4.txt, trial2-v2.txt, trial3-all.txt, trial4-all.txt (cause trials); scenarios-scratch/ and scenarios-live/ (raw replies, synthetic only; counts per run); runS-*.log; live-dryrun.txt, live-apply.txt, live-second-run.txt, live-files-vs-repo.txt; fp-before.txt, fp-after.txt, older-lines-check-final.txt; hashes-before.txt, hashes-after.txt (sha256 of files only); git-log-counts-*.txt; gw-pid-*.txt; probe.txt; health-final.txt, health-live.txt (the first run, WARN 1); strict-suite-full.txt, validator.txt; the scripts used (variant.sh, trial*.sh, runS.sh, scen48.py, run48.py, mk-scratch.sh, gw48.sh, fp48.sh, older48.py, hashes48.sh, scenF.py, scenC_live.py, livefilter.py).

## Package scan
Searched this package for Slack-token and key prefixes, emails, UUIDs, 9 to 11 character IDs starting U, C, T, W or D, and the CEO's Slack ID (grep -cF): 0 hits. (File hashes in hashes-*.txt and fp-*.txt are sha256 values of files, not secrets.)
