# Handover 51 to Claude Code on the LifeOS VM (P-61: the CFO counts "already handled" per event ID and status; gap 1 of handover 50)

Same Claude Code as handovers 1 to 50. Class 2 (ops/change-classes.md): one sentence in the CFO file, scratch-tested first. The CEO said yes on 2026-12-12 23:47 (APR-0156). Pull first: `cd ~/lifeos-ro && git pull -q` (expect "APR-0156" near the end of decisions/APPROVALS.md; if not, stop and tell the CEO). If the pull complains about modified gcal scripts, compare them byte for byte with the repo copies first and stop if they differ. Scratch copy `~/work51`. Return ONE patch `~/handover/handover51.patch` (git add -A; git diff --cached --binary; exclude contracts/registry/artifacts.yaml; `git apply --check` on a fresh clone) and `~/handover-51.tar.gz`.

## Same rules as handovers 48b and 50
Real-data rules (never print or copy any state, journal, calendar or Slack content; counts and yes or no only; synthetic "test-" items only in live tests; never print a gateway log, a log tail, a raw file, a Slack ID, a message hash or any part of a real line, not even an item name), the time window (no restart or agent run 03:30 to 05:10 AST; not across 05:25 to 05:40; runs end by 02:30 unless the CEO is present; the live part must be finished before 03:30), cost limits (under 0.05 USD per run, 1 USD per day), one gateway, explicit-session CLI route, no CEO Slack for tests.
STOP RULES: if one triggers, stop, install nothing live and ask the CEO. Do not decide to go on yourself, even if you think the cause is a scratch artifact. Say in your first message which stop rules you will check.

## The change (exact)
In the CFO Purchases rule (P-57) add, after the sentence "When a planned purchase is paid, append a new paid line that names the event ID of the planned line.", this text:
"The rule that an event ID already handled is not written again counts per event ID and status. A PURCHASE marked paid is new even when its event ID is the one of a planned line you already wrote: append the paid line. Skip a PURCHASE only when a line with the same event ID and the same status already exists, and then reply with the earlier result."
CFO version v1.18 to v1.19 (instruction set marker written once, never "vv"; the other CFO rule markers keep their numbers). Nothing else changes in any file. Expected old version: CFO v1.18; stop if it is not. The ADR-0018 line stays as it is.

## Part 1. Repo and scratch
In ~work51: the CFO agent file, the version line and the pins in the health check and the tests, and a small upgrade script deploy/loop8/loop8-cfo-paid-upgrade.sh in the style of loop8-p60-upgrade.sh (dry run; refuses unless the file is on CFO v1.18; gateway must be stopped; safe twice; edits the live file line by line; commits AGENTS.md only: "Loop 8 CFO paid per status v1.19 (APR-0156)"). Strict suite with -X dev -W error and the validator must pass.
Scratch (own state, own port, synthetic, handover 48 method), BEFORE any live step:
1. Forced live condition, 8 runs per arm, new test- names each time: the CFO first gets a planned PURCHASE (own event ID), then a paid PURCHASE that carries ONLY the planned event ID (exactly what the COO forwarded live), sent to the CFO with the same session route the COO uses. Arms: current live files (v1.18) and the new wording (v1.19). Report per arm: planned lines landed, paid lines landed, any older line changed.
2. Retry check, 4 runs on the new wording: the same paid PURCHASE (same ID, same status) sent twice: exactly one paid line, the second reply points to the earlier result.
3. Normal chain, 4 runs on the new wording: CLO "I plan to buy a test-xx" then "I paid N for the test-xx" through the COO: the planned and the paid CFO line both land.
4. Order edge, 2 runs: a paid PURCHASE arrives with an event ID that has no planned line: one paid line is written.
Targets: 1 on the new wording 8 of 8 paid lines landed; 2, 3 and 4 as stated; no older line edited in place; at most 1 cfo to coo send error in 12 hand-offs counted over parts 2 and 3 (scratch has no Slack: if errors are all "Slack notice could not be posted" messages, say so, count them separately, and stop and ask before going on). If any target fails, STOP and ask the CEO (the wording may need a change; the CEO is asked once more before it is installed).

## Part 2. Live install (only if Part 1 meets the targets)
Backups in ~/start51 first (the CFO file, health-check.py, hashes, line counts). Stop the gateway; dry run; apply; second run says "already"; the live file equals the repo file except the channel-ID line; start the gateway; one process; Slack probe 5 of 5; install the repo health-check.py; run it (PASS, WARN 0 or the known landing WARN explained in counts, FAIL 0; CFO v1.19; the COO, CHO and CLO unchanged; "state append-only" 0 lines removed). Then live scenarios, explicit-session CLO route, synthetic new names test-...5: plan then paid, 3 runs (the paid CFO line must land; report which event ID the COO forwarded, yes or no, planned or paid); one CHO paid; the 0 errors check in the send log. Report the counts honestly even if a run fails.

## Rollback
Stop the gateway; `git -C ~/loop1/workspaces/cfo revert --no-edit <the commit with the message "Loop 8 CFO paid per status v1.19 (APR-0156)">` (the CFO has other commits on top of the P-60 one, so revert by that message, not by HEAD); start the gateway; reinstall ~/start51/health-check.py.prev; revert the repo patch.

## Report (REPORT-51.md)
Per part: done, results as x of y, the live runs, raw in ~/handover/h51/ (synthetic only), end state, a plain statement that no token, ID or real item is in the package, and which stop rules you checked. `tar czf ~/handover-51.tar.gz -C ~ handover`.
