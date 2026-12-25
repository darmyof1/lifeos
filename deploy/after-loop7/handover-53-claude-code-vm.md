# Handover 53 to Claude Code on the LifeOS VM (P-62: the COO's send call names its fields; batch 1b finding)

Same Claude Code as handovers 1 to 52. Class 2 (ops/change-classes.md): one rule in the COO file, scratch-tested first. The CEO said "go with 1" on 2026-12-25 01:19 (APR-0157). Pull first: `cd ~/lifeos-ro && git pull -q` (expect "APR-0157" near the end of decisions/APPROVALS.md; if not, stop and tell the CEO). If the pull complains about modified gcal scripts, compare them byte for byte with the repo copies first and stop if they differ. Scratch copy `~/work53`. Return ONE patch `~/handover/handover53.patch` (git add -A; git diff --cached --binary; exclude contracts/registry/artifacts.yaml; `git apply --check` on a fresh clone) and `~/handover-53.tar.gz`.

## Same rules as handovers 48b to 51
Real-data rules (never print or copy any state, journal, calendar or Slack content; counts and yes or no only; synthetic "test-" items only in live tests; never print a gateway log, a log tail, a raw file, a Slack ID, a message hash or any part of a real line, not even an item name), the time window (no restart or agent run 03:30 to 05:10 AST; not across 05:25 to 05:40; runs end by 02:30 unless the CEO is present; the live part must finish before 03:30), cost limits (under 0.05 USD per run, 1 USD per day), one gateway, explicit-session CLI route, no CEO Slack for tests.
STOP RULES: if one triggers, stop, install nothing live and ask the CEO. Do not decide to go on yourself, even if you think the cause is a scratch artifact. Say in your first message which stop rules you will check.

## Why (batch 1b, your report REPORT-52)
In batch 1b the COO's two PURCHASE sends to the CFO for test-cushion9 used mode notify and came back queued, so the CFO never ran (no planned line, no paid line). The other 24 COO PURCHASE sends had no mode set and completed. The COO file says nothing about the mode (only "set timeoutSeconds to 240 and wait for the reply"); the CHO's calendar hand-off (APR-0075) names its fields and forbids mode notify. In the last 30 days the COO made 44 sends: 38 completed with no mode, 2 queued with no mode, 2 queued with notify, 1 error, 1 with no result.

## The change (exact)
Add to the COO file, as a new line after the Purchases rule, this rule (instruction set v1.10.17):
"- Send call (P-62, instruction set v1.10.17): every sessions_send you make to another agent uses exactly these fields: sessionKey agent:<id>:main (the id is cfo, clo, cho or cos), message (the whole task in plain words), mode followup, timeoutSeconds 240. Never set watch. Never use mode notify or resume. Do not look up the tool's API files or list sessions first. The returned reply is the result. If a call fails or returns queued, resend the same message once with the same fields."
COO version v1.10.16 to v1.10.17 (marker written once, never "vv"). Nothing else changes in any file. Expected old version: COO v1.10.16; stop if it is not. The Waiting, Handoff details and Purchases rules stay as they are. The chiefs' files do not change.

## Part 1. Repo and scratch
In ~work53: the COO file, the version line and pins in the health check and the tests, and an upgrade script deploy/loop8/loop8-coo-send-upgrade.sh in the style of loop8-cfo-paid-upgrade.sh (dry run; refuses unless the file is on COO v1.10.16; gateway stopped; safe twice; edits the live file line by line; commits AGENTS.md only: "Loop 8 COO send call v1.10.17 (APR-0157)"). Strict suite with -X dev -W error and the validator must pass.
Scratch (own state, own port, synthetic, handover 48 method), BEFORE any live step, new test- names each time. Read the mode and result of every COO send from the session record (counts only):
1. Plan then paid through the CLO, 4 pairs, new wording: both CFO lines land every time; every COO to CFO send has mode followup and completes.
2. CHO paid, 3 runs: same.
3. The CEO tells the COO a purchase directly (planned, then paid), 3 runs: same.
4. Other COO routes must not break: a status question that the COO answers from a chief ("what did I last tell the CLO about the test-xx", 2 runs) and a calendar add through the CoS (2 runs): the answers arrive and every COO send has mode followup.
5. Baseline arm on the current v1.10.16 wording, 6 runs of the plan-then-paid chain: report how many COO sends used notify or came back queued (to see whether scratch even reproduces the live problem; say so honestly if it does not).
Targets: in parts 1 to 4 (14 runs) 0 sends with mode notify or queued; all expected CFO lines land; no older line edited in place; at most 1 cfo to coo send error in the 14 runs (scratch has no Slack: if errors are only "Slack notice could not be posted" messages, count them separately and stop and ask before going on). If any target fails, STOP and ask the CEO.

## Part 2. Live install (only if Part 1 meets the targets)
Backups in ~/start53 first (the COO file, health-check.py, hashes, line counts). Stop the gateway; dry run; apply; second run says "already"; the live file equals the repo file except the channel-ID line; start the gateway; one process; Slack probe 5 of 5; install the repo health-check.py; run it (PASS, FAIL 0; the known landing WARN explained in counts; COO v1.10.17; the other four unchanged; state append-only 0 lines removed). Then the live repeat of batch 1b's failed requests with NEW names (test-cushion10): the CLO plans it, then the CLO paid, then the CFO is asked "How much have I spent on test-cushion10?", through the explicit-session CLI route, 3 pairs with 3 names. Report per pair: CFO planned line, CFO paid line, the mode and result of the COO sends (counts), and the send-log errors.

## Part 3. Read-only: the CoS journal (batch 1b #8)
For the Jan 18 test-meeting (cos-20261211-2242-cos-01) and the moved one (cos-20261211-2243-2-cos-01): does a Google event still exist in the TEST calendar on 2027-01-18 for the first one, yes or no, and how many test-meeting events exist on each day (counts)? Does the CoS build its calendar answer from the journal status of the ID, or from the push list? One sentence. No repair.

## Rollback
Stop the gateway; `git -C ~/loop1/workspaces/coo revert --no-edit <the commit with the message "Loop 8 COO send call v1.10.17 (APR-0157)">`; start the gateway; reinstall ~/start53/health-check.py.prev; revert the repo patch.

## Report (REPORT-53.md)
Per part: done, results as x of y, the live runs, raw in ~/handover/h53/ (synthetic only), end state, a plain statement that no token, ID or real item is in the package, and which stop rules you checked. `tar czf ~/handover-53.tar.gz -C ~ handover`.
