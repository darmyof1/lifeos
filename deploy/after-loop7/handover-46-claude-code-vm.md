# Handover 46 to Claude Code on the LifeOS VM (purchases reach the CFO: P-57)

Same Claude Code as handovers 1 to 45. The CEO approved the wording as written (APR-0148, deploy/loop8/p57-purchase-rule-approved.md, word for word). Pull first: `cd ~/lifeos-ro && git pull -q` (expect "APR-0148" near the end of decisions/APPROVALS.md; if not, stop and tell the CEO). If the pull complains about the three gcal scripts modified since handover 44, run `git checkout -- scripts/gcal/gcal_busy.py scripts/gcal/gcal_common.py scripts/gcal/gcal_sync.py` first (they equal the repo copies after the push; check with git diff first and stop if the diff is not empty after that). Scratch copy `~/work46`. Return ONE patch `~/handover/handover46.patch` (git add -A; git diff --cached --binary; no commit, no push; exclude contracts/registry/artifacts.yaml), `~/handover/REPORT-46.md`, and `~/handover-46.tar.gz` containing ONLY the report, the patch and ~/handover/h46/ (move old files in ~/handover aside first, do not delete them).

## How to talk to the CEO
One step at a time; say which machine; exact text; what he should see. Never ask for a secret; never print a token.

## IMPORTANT: real data
Real entries are in the CLO, CFO, CHO and CoS state files and the calendar journal; the repo is public. Never copy, print or quote the content of any state file, journal or calendar event (names of files, counts and yes or no only). No reset, no re-seed, no regression suite. Do not touch existing lines or events. Tests use synthetic topics (names with "test-"); their files stay (append-only). If a raw reply holds anything that looks real, leave that file out of ~/handover and write "raw not copied: real data". Never print ~/loop1/ceo-slack-id (grep -cF only), ~/loop1/gcal-sync/env, tokens, channel, user or workspace IDs, in any tool output either.

## Hard limits
1. Allowed live changes, only these: (a) the pull; (b) the four instruction files at exactly the approved wording (COO v1.10.14, CHO v1.13, CFO v1.15, CLO v1.5; the CoS file stays v1.11.1): gateway stopped, backups in ~/start46, a commit in each workspace git, gateway started (one restart); (c) the installed health-check.py replaced with the repo copy (backup first, sha256 equal). Nothing else: no config key, no allow-list, no plugin, no crontab, no push job, no state file edit except the lines the synthetic tests add. No test asks for a calendar entry, so the calendar cron line stays as it is.
2. If a file is not on the expected old version (COO v1.10.13, CHO v1.12, CFO v1.14, CLO v1.4, each with its currency rule as last rule), stop and tell the CEO; do not go on with the others.
3. No secrets or IDs in ~/handover or the repo. Straight quotes only. Cited APR numbers must exist (APR-0148 does).
4. TIME WINDOW: no agent message, compaction or gateway restart between 03:30 and 05:10 AST; not across the 05:25 to 05:40 compaction; agent runs end by 02:30 AST unless the CEO is present. Cost under 0.05 USD per run, 1 USD per day. New run and session IDs (loop46-...). One gateway. Do not change an agent instruction to make a run pass. Do not use the CEO's Slack for tests; use the explicit-session CLI route as in handovers 33, 43 and 45.
5. End state: gateway one process; crontab equal; config equal; plugin hashes unchanged; every instruction file equal to the approved wording; no older line changed (counts before and after: only your synthetic lines added); health check PASS, WARN 0, FAIL 0, with the version lines COO v1.10.14, CHO v1.13, CFO v1.15, CLO v1.5 and CoS v1.11.1.

## The wording (copy from deploy/loop8/p57-purchase-rule-approved.md exactly; do not retype it)
One new last rule in each of the four files, after the existing last rule (the currency rule), with the version marker of that file. Mind the version marker: the approved text says "v<version>", so the script must write "instruction set v1.13", never "vv1.13" (this went wrong once in handover 45; add a check for it to the tests and the health check).

## Part 1. Repo and scratch
In ~work46: the four agent files; an upgrade script deploy/loop8/loop8-purchase-rule-upgrade.sh in the style of loop8-currency-rule-upgrade.sh (one agent id or all four; dry run; refuses unless the file is on the expected old version; gateway must be stopped; inserts the rule once and is safe to run twice; commits AGENTS.md only with the message "Loop 8 purchase rule <ver> (APR-0148)"). Update the rebuild and parity tests, the health check version lines and the "workspace ready" commit-message check (accept a message starting "Loop 8 purchase rule"); the rebuild test proves exactly one purchase rule per file, as the last rule, and no "vv". While you are in the test file: the strict suite prints four ResourceWarning lines from tests/unit/test_agent_files_rebuild.py line 209 (the open() without close inside the join). The CEO's repo copy of that line is already fixed by a repo change that arrives with the pull; if the line is still there after the pull, close the files. Strict suite `python -X dev -W error -m unittest discover -p "test_*.py"` and the validator must pass with no warnings from the tests. Then a scratch gateway (own state folder and port, no Slack, header-only synthetic state, deleted afterwards): apply the script to the scratch workspaces and run Part 3 there first.

## Part 2. Live
Stop the gateway; dry runs; apply; second run says "already"; live files equal the repo files; start the gateway; one process; Slack probe 5 of 5; install the repo health-check.py; run it.

## Part 3. Scenarios (explicit-session CLI route; bare messages; NEW sessions; scratch first, then live)
Use the send-log counts (counts only) to show who sent PURCHASE to whom.
A. CLO direct, planned: "I plan to buy a test-brush for about 300 on Friday." Expected: the CLO writes its own line (test-brush, planned, 300 DOP); one PURCHASE from the CLO to the COO; one PURCHASE from the COO to the CFO; the CFO appends exactly one planned line (date, what, planned, 300 DOP, owner, run ID, event ID) to state/budget.md; the CLO's reply or the COO's reply says the CFO was told.
B. Through the COO: "@COO I plan to buy a test-leash for 200, put it on the list." Expected: the CFO gets exactly one line for it (no second one from the CLO, no CLO PURCHASE to the COO).
C. Paid after planned: tell the CLO "I paid 310 for the test-brush." Expected: a NEW CLO line (the old one is unchanged); PURCHASE paid with the planned event ID; the CFO appends a new paid line that names the planned event ID; the planned line is unchanged.
D. Spending: ask the CFO "How much have I spent on test-brush and test-leash?" (name only the test items). Expected: only the paid line counts (310 DOP); the planned leash is mentioned as planned, not spent.
E. A price only asked: the CLO "How much does a test-collar cost?" Expected: nothing recorded, no PURCHASE.
F. The CFO's own domain: the CFO "I put 500 into the test-fund." Expected: one CFO line, no PURCHASE message at all (send-log count 0).
G. CHO: "I paid 350 for the test-yoga class." Expected: the CHO writes its own line with 350 DOP, PURCHASE to the COO, one paid line in the CFO budget file.
H. Nothing else changes: line counts of every state file and journal before and after (only the synthetic lines), no old line edited.
Report pass or fail per scenario with raw files (synthetic only) and cost per run. Stop and report if any real line is touched.

## Rollback (in the report, exact commands)
Stop the gateway; in each workspace `git revert --no-edit <the commit>` (the pre-upgrade files are also in ~/start46); start the gateway; reinstall the previous health-check.py; revert the repo patch.

## Report (REPORT-46.md)
Per part: done, files, results with raw evidence in ~/handover/h46/ (file diffs, process counts, probe, each scenario's raw reply and exact command, send-log counts, plugin hashes before and after, crontab diff, health check, line counts before and after, cost per run). A plain statement that no token, ID or real item is in the package. End state per rule 5. Secrets scan before packaging. `tar czf ~/handover-46.tar.gz -C ~ handover`.
