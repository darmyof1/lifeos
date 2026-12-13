# Handover 51: P-61, the CFO counts "already handled" per event ID and status (APR-0156), 2026-12-13

## Result
P-61 is installed live. CFO v1.18 -> v1.19; no other agent file changed. All Part 1 targets met. The four live runs each landed their paid CFO line.
The live runs did NOT exercise the new sentence: in all 3 plan-then-paid runs the COO forwarded the new paid event ID, not the planned one. The fix is shown by the forced scratch condition only.
One send error appeared in the live runs (target was 0).

## Part 1: repo and scratch: done
- Sentence added, marker moved on the Purchases rule (v1.17 -> v1.19; Test items stays v1.18). ADR-0018 line unchanged.
- New script deploy/loop8/loop8-cfo-paid-upgrade.sh; health-check version pin and commit message; tests (one new test each in two files, three older expectations updated because the CFO moved on).
- Strict suite (-X dev -W error): 630 tests OK. Validator: 0 blocking failures, 1 warning (planned and draft files).
- Scratch: own state, own port, synthetic, handover 48 method (own-channel post rules removed). The forced PURCHASE messages were sent to the CFO's main session key by CLI with the inter-session header text the COO's messages carry, not through sessions_send.

| Test | Result |
|---|---|
| 1. Forced, current v1.18: planned lines / paid lines | 8 of 8 / 0 of 8 (gap 1 reproduced) |
| 1. Forced, new v1.19: planned lines / paid lines | 8 of 8 / 8 of 8 |
| 2. Same paid PURCHASE twice: exactly one paid line, second reply says already recorded | 4 of 4 |
| 3. Normal chain: planned and paid line both land | 4 of 4 |
| 4. Paid with no planned line: one paid line | 2 of 2 |
| Older lines edited in place | 0 |
| cfo -> coo send errors, parts 2 and 3 | 0 |

- In v1.18 the CFO also sent the COO 8 messages in 8 forced runs (all ok); v1.19 sent none.
- Observed, not diagnosed: in the chain runs the send log has 19 clo -> coo sends (all ok) for 8 CEO messages.
- A first counter counted a paid line as planned too (the line says "planned event ..."). The table uses the corrected count (status = third field).

## Part 2: live install: done
- Backups in ~/start51. Gateway stopped; dry run; applied; second run "already on v1.19"; live file differs from the repo file only in the channel-ID line; gateway started (one process, new PID); Slack probe 5 connected, 5 works.
- health-check.py installed from the patched copy. PASS 98, WARN 1, FAIL 0, INFO 6. CFO v1.19, COO v1.10.16, CHO v1.15, CLO v1.7, CoS v1.11.2. State append-only: 0 lines removed.
- WARN is the purchase landing check: 18 sends / 16 lines after install, 25 / 23 after the live runs. The difference stayed at 2 (handover 50 had two live paid purchases with no line), so every send made during the live runs has its line.

## Live runs (explicit-session CLI route, new test- names, 01:44 to 01:55 AST)
| Run | Planned CFO line | Paid CFO line | COO forwarded planned ID | COO forwarded paid ID |
|---|---|---|---|---|
| test-lamp5 (CLO) | yes | yes | no | yes |
| test-mirror5 (CLO) | yes | yes | no | yes |
| test-kettle5 (CLO) | yes | yes | no | yes |
| test-massage5 (CHO, paid only) | - | yes | not checked | not checked |

- Send log: 1 error during these runs: coo -> clo, SESSION_WORK_START_CHANGED, in the test-lamp5 plan run (the P-58 pattern: an agent answers with its own send). The planned line landed anyway.
- Reply text of the live runs was not kept; only counts and test- lines.

## End state
- Changed hashes: cfo/AGENTS.md and ~/loop1/health-check.py only. 28 state files have every older line identical (30 lines added). Crontab unchanged. One gateway. Scratch gateway stopped and scratch folder removed.
- Cost: scratch 0.093 USD, live 0.048 USD (all runs together).
- ~/h30home/lifeos-ro points to ~/work51 until the patch is pushed and pulled.

## Stop rules checked
APR-0156 present; live CFO was v1.18; each Part 1 target (none failed); no older line edited; cfo -> coo errors 0 (limit 1; no Slack-notice errors); window (runs ended 01:55 AST, before 02:30; restart at about 01:43, before 03:30); cost limits. None triggered.

## Not done
Rollback: not run (steps as written in the handover; previous health check in ~/start51/health-check.py.prev).

## Privacy
No token, ID of Slack or a person, or real item is in this package. It holds synthetic test- lines and counts.
