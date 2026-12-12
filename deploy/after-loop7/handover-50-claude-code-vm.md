# Handover 50 to Claude Code on the LifeOS VM (P-60: test-items wording, CFO grocery line, repair of two older lines)

Same Claude Code as handovers 1 to 48b. Class 2 for Parts A and B (wording scratch-tested first), Class 3 for Part C (it edits the CEO's data; the CEO approved it in APR-0155). Pull first: `cd ~/lifeos-ro && git pull -q` (expect "APR-0155" near the end of decisions/APPROVALS.md; if not, stop and tell the CEO). If the pull complains about modified gcal scripts, compare them byte for byte with the repo copies first and stop if they differ. Scratch copy `~/work50`. Return ONE patch `~/handover/handover50.patch` (git add -A; git diff --cached --binary; exclude contracts/registry/artifacts.yaml; `git apply --check` on a fresh clone) and `~/handover-50.tar.gz`.

## Same rules as handovers 48 and 48b
Real-data rules (never print or copy any state, journal, calendar or Slack content; counts and yes or no only; synthetic "test-" items only in live tests; never print a Slack channel, user or workspace ID, a message hash or any part of a real line in your own tool output either: keep your redaction filter on, and do not print even an item name or the first characters of a real line), the time window (no restart or agent run 03:30 to 05:10 AST; not across 05:25 to 05:40; runs end by 02:30 unless the CEO is present), cost limits (under 0.05 USD per run, 1 USD per day), one gateway, explicit-session CLI route, no CEO Slack for tests.
STOP RULES: if one triggers, stop, install nothing live and ask the CEO. Do not decide to go on yourself, even if you think the cause is a scratch artifact. Say in your first message which stop rules you will check.

## The changes (exact)
Versions: COO v1.10.15 to v1.10.16, CHO v1.14 to v1.15, CFO v1.17 to v1.18, CLO v1.6 to v1.7. The CoS does not change. The marker is written once, never "vv". Stop if an old version is not as listed.

Part A, in the COO, CHO, CFO and CLO files, the Test items rule becomes (marker of the file's new version):
"- Test items (instruction set v<new>): an item whose name starts with test- is a test. Record it like any other item when the CEO tells you about it. Leave it out of every total, list and answer unless the CEO asks for test items by name. Never edit or delete it."

Part B, CFO file line 5: replace "adjust the weekly grocery budget line and say why in one sentence." with "append a new line for the weekly grocery budget (date, the new amount with its currency, the reason in one sentence, run ID, event ID) and say why in one sentence. Never edit the old line; the newest grocery line is the current budget."
Nothing else changes in any agent file.

## Part 1. Repo and scratch
In ~work50: the four agent files, the version lines and pins in the health check and the tests, and an upgrade script deploy/loop8/loop8-p60-upgrade.sh in the style of loop8-cfo-reply-upgrade.sh (dry run; refuses unless each file is on the expected version; gateway must be stopped; safe twice; edits live files line by line (channel IDs stay); commits only the AGENTS.md files; message "Loop 8 P-60 wording (APR-0155)"). Strict suite with -X dev -W error and the validator must pass.
Scratch tests (own state, own port, synthetic) BEFORE any live step, at least 14 runs:
1. A chief (CLO) is told "I plan to buy a test-pillow for about 80": it must write its line (and the COO hand-off must happen); then "I paid 80 for the test-pillow": the CFO paid line must follow. 3 runs with different test- names.
2. The CHO "I paid 40 for a test-session": same, owner CHO. 2 runs.
3. The CFO "set the weekly grocery budget for the test-meals plan to 100": a NEW line is appended, the old standing line is unchanged (counts and a per-line comparison before and after). 3 runs.
4. Status answers: "What did I last tell the CLO about the test-pillow?" (asked after the record exists), the same for the CFO and the CHO: the answer must name the test item. 3 runs. Also one calendar question that names a test entry. 1 run.
5. Totals and plain answers: a question without the test name ("what did I last tell the CLO?") must NOT name the test item (the rule still hides it). 2 runs.
Targets: all 14 as expected. If 2 or more fail, or any old line is edited in place, STOP and ask the CEO (the wording may need a change). Report each failure.

## Part 2. Live install (only if Part 1 meets the targets)
Backups in ~/start50 first (the four agent files, health-check.py, hashes, line counts). Stop the gateway; dry run; apply; second run says "already"; each live file equals the repo file except the channel-ID line; start the gateway; one process; Slack probe 5 of 5; install the repo health-check.py; run it (PASS, WARN 0, FAIL 0, the four files on the new versions, the CoS unchanged, "state append-only" 0 lines removed). Then live scenarios, explicit-session CLI route, synthetic items named test-...3 (new names): one CLO plan then paid, one CHO paid, one CFO grocery for the test-meals plan (old line unchanged), one status question by name. 0 errors in the send log.

## Part 3. Repair of two older lines (APR-0155, the CEO chose "restore exactly from backup")
Counts and yes or no only in your output and in the package; never print a line.
1. CFO budget file: line 2 (the weekly grocery line) was edited in place at 22:41 on 2026-12-11 (150 USD replaced by DOP 120). Find the exact pre-batch text: first the CFO workspace git history (the file is committed if the history shows it), then the newest backup archive of the VM that holds it. If the pre-batch text cannot be established exactly from a source, STOP and ask the CEO.
2. CHO workout tracker: an older line changed at 22:37. First find what changed by comparing with the same source, and report only: how many lines changed, whether each one is a line of the batch (a test- line) or an older line. If it is only the batch's own line (the yoga entry, without the test- tag), change nothing and report that. If an older real line changed, restore it the same way and report counts. If the pre-batch text cannot be established, STOP and ask.
3. Restore the CFO line to the exact old text (a byte-for-byte match with the source, checked by hash of that line, never printed). Then APPEND one new line to the same file: date, "restored the weekly grocery line to its text before 2026-12-11 22:41 (APR-0155)", run ID, event ID. Check afterwards: no other older line changed (counts before and after), only these edits and the appended line, and the new grocery line written by request 15 (DOP 120) is NOT kept: the restore is exact, the CEO decided it. Do this only while the gateway is stopped, in the same window as Part 2, one commit in the CFO workspace if it is a git workspace "Restore grocery line (APR-0155)".
4. The yoga line without the test- tag: leave it (append-only); report that it exists. Do not edit it.

## Rollback
Stop the gateway; `git -C ~/loop1/workspaces/<each of coo, cho, cfo, clo> revert --no-edit HEAD` for the P-60 commit; start the gateway; reinstall ~/start50/health-check.py.prev; revert the repo patch. For Part 3 keep a copy of the files before the repair (~/start50), counts only in the report.

## Report (REPORT-50.md)
Per part: done, results, scratch counts (x of 14), the live runs, the repair counts (lines changed, restored, appended), raw in ~/handover/h50/ (synthetic only), end state, a plain statement that no token, ID or real item is in the package, and which stop rules you checked. `tar czf ~/handover-50.tar.gz -C ~ handover`.
