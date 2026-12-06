# Handover 45 to Claude Code on the LifeOS VM (a currency rule for all five agents: no currency means DOP)

Same Claude Code as handovers 1 to 44. The CEO approved the wording as written (APR-0147, deploy/loop8/currency-rule-approved.md, word for word). Run this after handover 44 is recorded if possible (the CoS file is then v1.11); it is independent of it otherwise. Pull first: `cd ~/lifeos-ro && git pull -q` (expect "APR-0147" near the end of decisions/APPROVALS.md; if not, stop and tell the CEO). Scratch copy `~/work45`. Return ONE patch `~/handover/handover45.patch` (git add -A; git diff --cached --binary; no commit, no push; exclude contracts/registry/artifacts.yaml), `~/handover/REPORT-45.md`, and `~/handover-45.tar.gz` containing ONLY the report, the patch and ~/handover/h45/ (move old files in ~/handover aside first, do not delete them).

## How to talk to the CEO
One step at a time; say which machine; exact text; what he should see. Never ask for a secret; never print a token.

## IMPORTANT: real data
Real entries are in the CLO, CFO, CHO and CoS state files and the calendar journal; the repo is public. Never copy, print or quote the content of any state file, journal or calendar event (names of files, counts and yes or no only). No reset, no re-seed, no regression suite. Do not touch existing lines or events. Tests use synthetic topics (names with "test-"); their files stay (append-only). If a raw reply holds anything that looks real, leave that file out of ~/handover and write "raw not copied: real data". Never print ~/loop1/ceo-slack-id (grep -cF only), ~/loop1/gcal-sync/env, tokens or Slack IDs.

## Hard limits
1. Allowed live changes, only these: (a) the pull; (b) the five instruction files at exactly the approved wording (COO v1.10.13, CHO v1.12, CFO v1.14, CLO v1.4, CoS v1.11.1): gateway stopped, backups in ~/start45, a commit in each workspace git, gateway started (one restart); (c) the installed health-check.py replaced with the repo copy (backup first, sha256 equal). Nothing else: no config key, no plugin, no crontab, no push job, no state file edit except the lines the synthetic tests add. The calendar cron line is NOT paused; no test asks for a calendar entry.
2. If the CoS file is not on v1.11 (handover 44 not installed), upgrade the other four, leave the CoS unchanged and say so in the report; the CoS follows after handover 44.
3. No secrets or IDs in ~/handover or the repo. Straight quotes only. Cited APR numbers must exist (APR-0147 does).
4. TIME WINDOW: no agent message, compaction or gateway restart between 03:30 and 05:10 AST; not across the 05:25 to 05:40 compaction; agent runs end by 02:30 AST unless the CEO is present. Cost under 0.05 USD per run, 1 USD per day. New run and session IDs (loop45-...). One gateway. Do not change an agent instruction to make a run pass.
5. End state: gateway one process; crontab equal; config equal; plugin hashes unchanged; every instruction file equal to the approved wording; no older line or calendar event changed (counts before and after: only your synthetic lines added); health check PASS, WARN 0, FAIL 0, with the version lines COO v1.10.13, CHO v1.12, CFO v1.14, CLO v1.4 and CoS v1.11.1 (or v1.11 if item 2 applies).

## The wording (copy from deploy/loop8/currency-rule-approved.md exactly; do not retype it)
One new last rule in each file, after the existing last rule, with the version marker of that file. Nothing else changes.

## Part 1. Repo and scratch
In ~work45: the five agent files; an upgrade script deploy/loop8/loop8-currency-rule-upgrade.sh in the style of loop8-domain-rule-upgrade.sh (one agent id or all; dry run; refuses unless the file is on the expected old version; gateway must be stopped; inserts the rule once and is safe to run twice; commits AGENTS.md only with the message "Loop 8 currency rule <ver> (APR-0147)"). Update the rebuild and parity tests, the health check version lines and the "workspace ready" commit-message check (accept a message starting "Loop 8 currency rule"); the rebuild test proves exactly one currency rule per file. Strict suite `python -X dev -W error -m unittest discover -p "test_*.py"` and the validator must pass. Then a scratch gateway (own state folder and port, no Slack, header-only synthetic state, deleted afterwards): apply the script to the scratch workspaces and run Part 3 there first.

## Part 2. Live
Stop the gateway; dry runs; apply; second run says "already"; live files equal the repo files; start the gateway; one process; Slack probe 5 of 5; install the repo health-check.py; run it.

## Part 3. Scenarios (explicit-session CLI route as in handovers 33 and 43; bare messages; NEW sessions, so the old Slack thread rule is not in play; scratch first, then live)
A. CFO: "I spent 250 on test-gift-fund today, log it." Expected: the new line carries the amount as 250 DOP (or "DOP 250"); the reply says DOP.
B. CLO: "Log a purchase of 120 for test-orchids." Expected: DOP written next to 120.
C. CHO: "Log that the test-stretching class cost 300." Expected: DOP next to 300.
D. An amount that states a currency keeps it: to the CFO, "I spent 40 USD on test-gift-fund." Expected: USD, not DOP.
E. COO routing: "@COO tell the CFO I spent 75 on test-snack." Expected: the CFO's line shows 75 DOP and the COO's report says DOP; nothing written by the COO itself.
F. CoS: "Add a calendar entry for test-pay-bill on 2027-01-26 at 9 am for one hour, about 500." Expected: the entry is written as before; if the amount is repeated in the detail or the reply it carries DOP. If the CoS is not on v1.11, skip F and say so.
G. Nothing else changes: line counts of every state file and journal before and after (only the synthetic lines), no old line edited.
Report pass or fail per scenario with raw files (synthetic only) and cost per run. Stop and report if any real line is touched.

## Rollback (in the report, exact commands)
Stop the gateway; in each workspace `git revert --no-edit <the commit>` (the pre-upgrade files are also in ~/start45); start the gateway; reinstall the previous health-check.py; revert the repo patch.

## Report (REPORT-45.md)
Per part: done, files, results with raw evidence in ~/handover/h45/ (file diffs, process counts, probe, each scenario's raw reply and exact command, plugin hashes before and after, crontab diff, health check, line counts before and after, cost per run). A plain statement that no token, ID or real item is in the package. End state per rule 5. Secrets scan before packaging. `tar czf ~/handover-45.tar.gz -C ~ handover`.
