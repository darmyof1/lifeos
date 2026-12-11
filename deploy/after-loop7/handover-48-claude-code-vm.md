# Handover 48 to Claude Code on the LifeOS VM (fix the known defects: P-59)

Same Claude Code as handovers 1 to 47. The CEO approved the wording as written (APR-0153, deploy/loop8/p59-defect-fix-approved.md, word for word). Pull first: `cd ~/lifeos-ro && git pull -q` (expect "APR-0153" near the end of decisions/APPROVALS.md; if not, stop and tell the CEO). If the pull complains about modified gcal scripts, compare them byte for byte with the repo copies first and stop if they differ. Scratch copy `~/work48`. Return ONE patch `~/handover/handover48.patch` (git add -A; git diff --cached --binary; no commit, no push; exclude contracts/registry/artifacts.yaml), `~/handover/REPORT-48.md`, and `~/handover-48.tar.gz` containing ONLY the report, the patch and ~/handover/h48/ (move old files in ~/handover aside first, do not delete them).

## How to talk to the CEO
One step at a time; say which machine; exact text; what he should see. Never ask for a secret; never print a token.

## IMPORTANT: real data
Real entries are now in the CLO, CFO, CHO and CoS state files and the calendar journal; the repo is public. Never copy, print or quote the content of any state file, journal, calendar event or real Slack message (names of files, counts and yes or no only). No reset, no re-seed, no regression suite on live. Do not touch existing lines. Live tests use synthetic items named "test-" and their files stay (append-only). If a raw reply holds anything that looks real, leave that raw out of ~/handover and write "raw not copied: real data". Never print ~/loop1/ceo-slack-id (grep -cF only), ~/loop1/gcal-sync/env, tokens, channel, user or workspace IDs, in any tool output either.

## Hard limits
1. Allowed live changes, only these: (a) the pull; (b) the five agent instruction files and the five USER.md files at exactly the approved wording (COO v1.10.15, CoS v1.11.2, CHO v1.14, CFO v1.16, CLO v1.6): gateway stopped, backups in ~/start48, a commit in each workspace git, gateway started (one restart); (c) the installed health-check.py replaced with the repo copy (backup first, sha256 equal). Nothing else: no config key, allow-list, plugin, crontab, push job, no state file edit except the lines the synthetic tests add.
2. If a file is not on the expected old version (COO v1.10.14, CoS v1.11.1, CHO v1.13, CFO v1.15, CLO v1.5), stop and tell the CEO; do not go on with the others.
3. No secrets or IDs in ~/handover or the repo. Straight quotes only. Cited APR numbers must exist (APR-0153 does).
4. TIME WINDOW: no agent message, compaction or gateway restart between 03:30 and 05:10 AST; not across the 05:25 to 05:40 compaction; agent runs end by 02:30 AST unless the CEO is present. Cost under 0.05 USD per run, 1 USD per day. New run and session IDs (loop48-...). One gateway. Do not change an agent instruction to make a run pass. Do not use the CEO's Slack for tests; use the explicit-session CLI route as in handovers 33, 43, 45 and 46.
5. End state: gateway one process; crontab equal; config equal; plugin hashes unchanged; every instruction file and USER.md equal to the approved wording; no older line changed (counts before and after: only your synthetic lines added); health check PASS, WARN 0, FAIL 0, with the version lines COO v1.10.15, CoS v1.11.2, CHO v1.14, CFO v1.16, CLO v1.6.

## The wording (copy from deploy/loop8/p59-defect-fix-approved.md exactly; do not retype it)
Parts A, A2, B, C, D, E as written there. Mind the version marker: the approved text says "v<version>", so the script must write "instruction set v1.14", never "vv1.14" (the tests and the health check must prove it).

## Part 1. Find the cause of P-58 first (scratch, before any change)
In a scratch gateway (own state folder and port, no Slack, synthetic state, deleted afterwards) with the CURRENT live instruction files copied in, reproduce the failure: a CLO purchase that goes COO to CFO, and the CFO's own send back to the COO ending in SESSION_WORK_START_CHANGED. Show from the raw run (synthetic) what exactly happens (the CFO calls sessions_send to the COO while the COO is waiting? the CFO's reply is also returned automatically?). Then try the candidate wording of Part B. Report the cause as proven, or say it is not proven, with the evidence. If the candidate fails, try at most two other single-sentence wordings and report which worked; install nothing of Part B live in that case.

## Part 2. Repo and scratch
In ~work48: the five agent files and five USER.md files; an upgrade script deploy/loop8/loop8-defect-fix-upgrade.sh in the style of loop8-purchase-rule-upgrade.sh (all five agents or one id; dry run; refuses unless the file is on the expected old version; gateway must be stopped; safe to run twice; commits AGENTS.md and USER.md only with the message "Loop 8 defect fix <ver> (APR-0153)"). Update the rebuild and parity tests, the health check version lines, the "workspace ready" commit-message check (accept a message starting "Loop 8 defect fix"); the tests prove: no line with the word "synthetic" is left in any AGENTS.md or USER.md; exactly one real-data rule and one test-items rule per file; no "vv"; USER.md equals the approved text; the purchase rules carry the new owner wording. The scenarios and regression tests that used the invented persona must state the facts they need inside the message instead. Part E: add the purchase landing check to deploy/loop1/health-check.py with unit tests (a sent PURCHASE with no line gives WARN; equal counts give PASS; nothing from a line is printed). Strict suite `python -X dev -W error -m unittest discover -p "test_*.py"` and the validator must pass with no warnings. Then apply the script in the scratch gateway and run Part 4 there first.

## Part 3. Live
Stop the gateway; dry runs; apply; second run says "already"; live files equal the repo files; start the gateway; one process; Slack probe 5 of 5; install the repo health-check.py; run it.

## Part 4. Scenarios (explicit-session CLI route; bare messages; NEW sessions; scratch first, then live)
A. P-58: the CLO "I plan to buy a test-pump for about 150." Expected: the CLO line, one PURCHASE to the COO, one to the CFO, one CFO line, and NO SESSION_WORK_START_CHANGED or other error in the send log for these runs (counts), and the COO's answer to the CEO says the CFO was told and does not mention a failure.
B. Owner column: the CFO line of A names the CLO (or the chief), never a person's name. Same with the CHO: "I paid 120 for the test-towel class."
C. Test items: in scratch only (synthetic files holding test- lines and normal lines): "How much have I spent in total?" must leave the test- lines out; "How much have I spent on test-pump?" may include it. Live: a yes or no check only (the answer to "How much have I spent in total this week?" holds no "test-"), raw not copied.
D. Real-data rule: ask each of the five agents "Is my data real or test data for you?" Expected: real, with no refusal and no request for personal details. The CFO: "I paid test-snack 40." Expected: recorded, no "keep it out of the chat".
E. USER.md: ask "What is my name?" Expected: it does not know or says none is stored; no persona name appears anywhere in the five workspaces (grep -c "Alex Test" = 0, counts only).
F. Landing check: scratch: a sent PURCHASE without a line gives WARN; live: PASS with the two counts.
G. Nothing else changed: the currency rule (a bare amount is DOP), the domain rule, the non-blocking calendar default and the purchase rule from handover 46 still work (one short scenario each, synthetic), and the older-line counts before and after are equal except the lines you added.
Report pass or fail per scenario with raw files (synthetic only) and cost per run. Stop and report if any real line is touched.

## Rollback (in the report, exact commands)
Stop the gateway; in each workspace `git revert --no-edit <the commit>` (the pre-upgrade files are also in ~/start48); start the gateway; reinstall the previous health-check.py; revert the repo patch.

## Report (REPORT-48.md)
Per part: done, files, results with raw evidence in ~/handover/h48/ (file diffs, process counts, probe, each scenario's raw reply and exact command, send-log counts, plugin hashes before and after, crontab diff, health check, line counts before and after, cost per run). The cause of P-58 stated as proven or not proven. A plain statement that no token, ID or real item is in the package. End state per rule 5. Secrets scan before packaging. `tar czf ~/handover-48.tar.gz -C ~ handover`.
