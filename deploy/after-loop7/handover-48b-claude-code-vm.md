# Handover 48b to Claude Code on the LifeOS VM (Class 1 follow-up to P-58: one sentence in the CFO file)

Same Claude Code as handovers 1 to 48. Class 1 (ops/change-classes.md): one sentence inside an already approved rule. The CEO said yes (APR-0154). Pull first: `cd ~/lifeos-ro && git pull -q` (expect "APR-0154" near the end of decisions/APPROVALS.md; if not, stop and tell the CEO). If the pull complains about modified gcal scripts, compare them byte for byte with the repo copies first and stop if they differ. Scratch copy `~/work48b`. Return ONE patch `~/handover/handover48b.patch` (git add -A; git diff --cached --binary; no commit, no push; exclude contracts/registry/artifacts.yaml), `~/handover/REPORT-48b.md`, and `~/handover-48b.tar.gz` containing ONLY the report, the patch and ~/handover/h48b/ (move old files in ~/handover aside first, do not delete them).

## Same rules as handover 48
How to talk to the CEO, real-data rules (never print or copy any state, journal, calendar or Slack content; counts and yes or no only; synthetic "test-" items only in live tests; never print a Slack channel, user or workspace ID in your own tool output either: keep your redaction filter on), the time window (no restart or agent run 03:30 to 05:10 AST; not across 05:25 to 05:40; runs end by 02:30 unless the CEO is present), cost limits, one gateway, explicit-session CLI route, no CEO Slack for tests, secrets scan before packaging, straight quotes only. Allowed live changes, only: (a) the pull; (b) the CFO AGENTS.md at exactly the wording below (gateway stopped, backup in ~/start48b, a commit in the CFO workspace git, gateway started: one restart); (c) the installed health-check.py replaced with the repo copy (backup first, sha256 equal). Nothing else.

## The change (exact)
In the CFO purchase rule replace the sentence
"Answer in your normal reply; do not use sessions_send to answer the COO."
with
"Your reply to the PURCHASE message is your normal reply; never use sessions_send to the COO to confirm, answer or report on it."
The CFO version becomes v1.17 (instruction set marker "v1.17", never "vv"). Nothing else changes in any file. Expected old version: CFO v1.16; stop if it is not.

## Part 1. Repo and scratch
In ~work48b: the CFO agent file; the CFO version line in the health check and the tests that pin v1.16; a small upgrade script deploy/loop8/loop8-cfo-reply-upgrade.sh in the style of loop8-defect-fix-upgrade.sh (dry run; refuses unless the file is on CFO v1.16 with the old sentence; gateway must be stopped; safe twice; edits the live file line by line because it holds a channel ID the repo file does not; commits AGENTS.md only with the message "Loop 8 CFO reply v1.17 (APR-0154)"; health check accepts that message). Strict suite `python -X dev -W error -m unittest discover -p "test_*.py"` and the validator must pass with no warnings. Scratch gateway (own state folder and port, no Slack, synthetic state, deleted afterwards), the same method as the handover 48 cause trials: at least 12 hand-offs with the new sentence (CLO "plan" and "paid", CHO "paid", and the chain where the CEO tells the COO) and the count of cfo-to-coo errors in the send log. Target: 0 errors. Report the number honestly; if it is above 1 in 12, stop, install nothing and tell the CEO.

## Part 2. Live
Stop the gateway; dry run; apply; second run says "already"; the live file equals the repo file except the one channel-ID line; start the gateway; one process; Slack probe 5 of 5; install the repo health-check.py; run it (PASS, WARN 0, FAIL 0, CFO v1.17, the other four unchanged).

## Part 3. Live scenarios (explicit-session CLI route, new sessions loop48b-..., synthetic)
A. The CLO "I plan to buy a test-brush2 for about 90." Expected: the CLO line, one PURCHASE to the COO, one to the CFO, one CFO line, 0 errors in the send log, and the COO's answer says the CFO was told without mentioning a failure. Run it three times with different items.
B. The CHO "I paid 60 for the test-class2." Expected: the same, owner CHO.
C. No older line changed (counts before and after, only your synthetic lines added); crontab, config and plugin hashes equal.

## Rollback
Stop the gateway; `git -C ~/loop1/workspaces/cfo revert --no-edit HEAD`; start the gateway; reinstall the previous health-check.py (~/start48b); revert the repo patch.

## Report (REPORT-48b.md)
Per part: done, results, the scratch count of errors out of hand-offs, the live runs, raw in ~/handover/h48b/ (synthetic only), end state, a plain statement that no token, ID or real item is in the package. `tar czf ~/handover-48b.tar.gz -C ~ handover`.
