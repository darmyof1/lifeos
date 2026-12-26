# Report, handover 56, Part 1 (scratch only): bus step 1, purchases on the bus

Nothing live was changed. Part 2 has NOT started; it waits for "install 56".

## 1. Result against the marks

| Mark | Result |
|---|---|
| 15 of 15 purchases in each repeat, one owner line and one CFO line each, 0 PURCHASE messages, 0 duplicates, 0 older lines edited | 15, 15, 15 of 15 (repeat 2: first attempt 14 of 15 was a test fault, rerun 15 of 15; both kept) |
| old-way requests not worse than without the bus | MISSED on the formal comparison: with the bus 10, 9, 8 of 10; without it 10, 9, 10 (the first run, 10, is the mark). See section 4. |
| crash, double-event, two-process and write-over cases, 5 of 5 each | 20 of 20 (case 4 run 5: first attempt a test fault, rerun passed) |
| install and rollback leave the rest of the files as they were | yes (hash comparison of every file, see section 5) |
| no change after the first scored run | kept for the plugin, the agent text and the install scripts (hash 02bbeceac9014620 before and after). Two harness-only changes, see section 3. |

## 2. The ten fixes, each with a test that failed first (tests-before-fix.txt: 8 node and 14 Python tests failed on the handover-55 code)

1. COO Send call (P-62) rule: the install takes out exactly two sentences about PURCHASE messages ("Send the CFO each purchase once..." and "When you route a purchase ... do not send PURCHASE") and keeps the rest. It also stops, naming the rule, if any other rule of the five files still speaks of PURCHASE messages. List found in the live files, by rule name: the four "Purchases (P-57, ...)" rules (coo, cho, cfo, clo; they leave) and "Send call (P-62, instruction set v1.10.17)" in the COO (edited). The CoS file holds none. Tests: test_bus_step1 (coo rule, other-rule stop, dry run).
2. Purchases go to the owner's topic file: purchase.recorded takes a topic, chosen from the owner's index (bus_read view topics lists the usable ones). The line is built column by column from the topic's columns. Also found and fixed: the live index writes the file as state/<name>, which the old code refused for every topic (record.logged too); .csv files and topics whose columns do not fit are refused with the list. Tests: round3 "2 ..." (5 tests). Live layouts (names and columns only): of the live topic files only the CLO online-purchases file fits (16 columns: date, site, item, amount, order no, status, courier, shipper, tracking, pounds, import cost DOP, price/pound DOP, total cost DOP, note, run ID, event ID). The bus fills date, item, amount (a non-DOP currency is written after the amount), status, note (only for a payment that follows a plan), run ID and event ID and puts a dash in the other columns. Note for the CEO: in that file the status column holds delivery states in the old lines; a bus line puts the purchase status (planned, paid, ...) there. No CHO or CFO topic fits (no amount column).
3. "spent": one total per currency (100 DOP and 35 USD are never added). An item name with a trailing remark in brackets ("tea set (second one)") counts as the plain item. Tests: round3 "3 ..." (2).
4. A bus line lost by a rewrite from an older copy: the 15-second check and the health check compare every bus line with its file; a missing or doubled line is reported once (event, agent, file, never content) and never put back. The four agents are told to change bus-written files only by appending. Tests: round3 "4 ..." (2), test_health_check_bus_lines (2), hard case 4 (5 of 5).
5. Check and append are one step under the store's write lock, so two processes cannot both append. Test: round3 "5 two real processes" (two real node processes with a slowed append: before the fix 2 lines, after 1), hard case 3 (two processes and a real CLI run, 5 of 5).
6. One generic phone alert ("LifeOS: a record needs checking") per failed event or missing line, through the alertCommand of the plugin config (the live install sets ~/bin/notify-ceo.sh). No item, amount or ID. A failing alert blocks nothing. Test: round3 "6 ...". In scratch the alert command is a recorder: no real phone alert was sent by any test.
7. Health check: the purchase landing counter is dropped while the bus is on and replaced by the bus-lines check. Test: test_health_check_bus_lines.
8. Rollback undoes only what the install added, removed or edited, from a manifest saved with the backup; later changes stay; if an installed line was changed afterwards it stops before writing and names the file. Tests: test_bus_step1 (3).
9. Restore test: scripts/ops/restore-bus-check.sh plus a run of the REAL backup-weekly.sh with a throw-away key pair: integrity ok, counts equal (events, failed, writes, notices), a changed store is reported as different, a damaged copy fails. Tests: test_bus_restore_and_alert.
10. scripts/ops/gateway-error-alert.sh: one phone alert per hour at most when the gateway log shows a billing or login error, with the count only. The crontab line is in the file header (every 10 minutes) and is NOT installed. Tests: test_bus_restore_and_alert (5).

Also needed and fixed in the health check (found by running it on the scratch copy): after the install it would have FAILed the "read-only" and "file tools limited" checks (the bus tools in alsoAllow) and the parity of the four changed agent files with their repo copies. Now the bus tools are allowed (and required) when the bus is on, and the repo copy gets the same edits before the comparison.

## 3. What changed after practice and after the first scored run

Practice runs (not scored, set aside in runs-practice/): two of the 15 purchases (first 2 of 15 right because the scratch has no Slack; second 15 of 15), one old-way run, one set of hard cases. They led to: games added to the COO's owner list, a rule to ask when an item fits both areas, a rule to give an item its plain name (second or another goes in the note), and the brackets rule in code. All before the first scored run.
After the first scored run: no change to the plugin, the agent text, the install scripts or the health check. Two harness-only changes: (a) the runner did not recognise the owner question "sleep (CHO) or the home (CLO)?" in purchases repeat 2, request 13 (test fault; rerun 15 of 15); (b) hard case 4 now keeps the first reply (run 5 had failed as a test fault with no purchase recorded and no reply kept; rerun passed). Restarts of the scored runs: 0. Both first attempts are kept in runs-first-attempt/.

## 4. Old-way requests (the missed mark) and why I read it as noise

Without the bus: 10, 9, 10 (the 9: request 8, purchase plus calendar, once). With the bus: 10, 9 (request 7), 8 (requests 3 and 7). Request 7 (a log plus a calendar entry) failed because the CoS asked for a duration instead of assuming one hour; request 3 once because the CoS edited its own older journal line. Neither touches purchases. To check, request 7 was run 6 more times with and 6 times without the bus: 6 of 6 and 6 of 6. The old way varies from run to run, with or without the bus, but the formal mark (bus not below the first baseline run) is missed and I do not claim it.

## 5. Install, rollback, health check, restore (scratch copy of the live layout: live agent files, live config structure without tokens, live plugins ceo-ledger, send-log and gate-plugin, synthetic state with the live file names and topic columns)

- Dry run: no file changed. Install: only openclaw.json, the four agent files and the new plugin folder changed; second run says "already"; rollback gives every file back as before (hash compared).
- Health check on the installed scratch copy: bus tools, bus store and bus-lines lines PASS; the COO parity PASS. The chiefs' comparison, end to end with a made-up channel-ID file in the live format (never the live file): all five AGENTS.md parity lines PASS; after one line of the CHO agent file was changed, the CHO line FAILs and the others still PASS (runs/parity56.txt, parity56-after-change.txt). No health-check fix was needed.
- Scratch difference: no Slack, so a chief's "required Slack post" fails and it reports a blocker to the COO with sessions_send; the PURCHASE-message check therefore reads the agents' transcripts for messages that start with PURCHASE (0 found in every scored run).

## 6. Checks

Plugin tests 70 of 70; strict Python suite 655 OK; validator: ONE blocking failure, expected and known: APR-0162 (reserved for the CEO's "install 56") is not yet in decisions/APPROVALS.md. No other failure.

## 7. Cost and time

Scored runs 0.15 USD (15 purchases about 0.033 each repeat, 10 old-way about 0.026, hard cases 0.029 for 20); the whole of Part 1 including practice and diagnosis about 0.43 USD. No billing error. Wall time of the scored runs about 70 minutes.

## 8. Exact list of live changes in Part 2 (nothing below has been done)

1. Backup to ~/start56: the four agent files, openclaw.json, health check, backup script, crontab.
2. Stop the gateway; dry run; install; second run "already"; start the gateway.
3. New plugin folder ~/loop1/state/extensions/event-bus; new config entry plugins.entries.event-bus (store path, workspaces, types purchase.recorded, notice file, alertCommand ~/bin/notify-ceo.sh); bus_publish, bus_read, bus_finish added to the tools of coo, cho, cfo, clo.
4. coo, cho, cfo, clo AGENTS.md: the old Purchases (P-57) rule out, one Purchases-on-the-bus rule in; two sentences out of the COO Send call (P-62) rule. A git commit in each of the four workspaces. CoS unchanged.
5. New folder ~/loop1/bus (bus.sqlite, notices.jsonl).
6. Health check and backup script installed from the repo copies.
7. One new crontab line: scripts/ops/gateway-error-alert.sh every 10 minutes.
Rollback: stop the gateway, bash ~/lifeos-ro/deploy/loop8/bus-step1/bus-step1-rollback.sh, start the gateway, put back the crontab, health check and backup script from ~/start56.

## 9. Statement

No live file, config, plugin, crontab, agent or gateway was touched; one live gateway ran throughout. No token, WirePusher ID, Slack ID or real item is in the package (scanned, see below). The scratch agent files contain the live agent text including channel IDs; they stay in ~/scratch56-* and are not in the package.

Note on one ID: a scratch agent reply (old-way baseline repeat 3) quoted a Slack channel ID taken from the live agent file. It was found by the package scan, replaced by a placeholder in runs/old10base-r3.json, and the scan was rerun clean. The same ID was also shown once in the terminal output of that scan. It is not in the patch or any other file.

# Planning chat's review of Part 1 (2026-12-26)
Checked: the raw result files, the first failed attempts, the code, the install and rollback scripts, the plugin tests (70 of 70) and separate probes.
- Purchases 15, 15, 15 and hard cases 20 of 20: confirmed. The repeat 2 first attempt was a test fault (the agent asked a correct owner question). The 15 requests ran twice in practice first, so they are not unseen.
- Old-way comparison (29 of 30 without the bus, 27 of 30 with it): the three bus misses are CoS faults (twice a question about duration, once an older journal line edited), and the CoS file and its tools do not change in this step. Accepted as not caused by the bus. The CoS editing its journal is a fault of today's live system too; it goes away when calendar moves to the bus.
- Found by probe: (a) two identical purchases sent so fast that both arrive before the agent answers the first are kept as one, and the agent says so. The live Slack test must wait for the first answer. (b) gateway-error-alert.sh compared the first 19 characters of a line with a time; with JSON log lines every old error counted, so one error would alert every hour of the day. Fixed in this commit, with a test.
- Verdict: ready for Part 2 on the CEO's word.
