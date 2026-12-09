# REPORT-46: purchases reach the CFO (P-57; APR-0148, amended by APR-0150 and APR-0151)

Result: installed live on 2026-12-08 at 05:51 AST. Health check PASS 98, WARN 0, FAIL 0 (after the install and again after the scenarios) with COO v1.10.14, CHO v1.13, CFO v1.15, CLO v1.5 and CoS v1.11.1. Live scenarios A to H pass. The CEO was asleep during the live part (their message: continue, I will go to sleep).

## Two defects in the first wording, found in scratch before anything went live (`finding-C.md`)
1. With APR-0148 as first written, the COO dropped the paid message of a planned purchase: the chiefs send it with the planned event ID and the COO rule said "Send it once per event ID". Fixed by APR-0150.
2. With APR-0150, 8 of 14 CLO notices went to the CoS (the only session key in the CLO file was the CoS one) while the CLO reported the COO as told. I tried the session key in a throwaway scratch copy (8 of 8 to the COO) and proposed it; approved as APR-0151.
The repo wording is always taken from `deploy/loop8/p57-purchase-rule-approved.md`.

## Part 1. Repo and scratch (done)
- Patch (`handover46.patch`, 8 files, on top of commit d7126ba): the four agent files (one new last rule each, "instruction set v..." with one v); `deploy/loop8/loop8-purchase-rule-upgrade.sh` (new: one agent or all four; `--dry-run`; checks all agents first and changes nothing if one is not on the expected old version with the currency rule last; gateway must be stopped; "already" on a second run; commits AGENTS.md only, "Loop 8 purchase rule <ver> (APR-0148)"); `deploy/loop1/health-check.py` (version lines, the new commit message, and a new "no doubled v in a version marker" line per agent); the rebuild and health tests (one purchase rule per file, last, equal to the approved text, no "vv"; CoS unchanged).
- Strict suite 593 tests OK, no test warnings (the ResourceWarning line was already fixed by the pulled repo). `git apply --check` OK on a fresh clone. Validator 0 blocking on the patch; once the new script is tracked it reports 1 blocking "not in registry" for `deploy/loop8/loop8-purchase-rule-upgrade.sh` (the registry is excluded from patches: the planning chat registers it).
- Scratch (own state and port, no Slack, header-only synthetic state, deleted). Runs: `runP-scratch.log` and `runP2` (APR-0148), `runP3`, `runR`, `runT` (APR-0150 and the trial), `runV-scratch.log` (APR-0151: A to G plus a CHO planned-then-paid pair, all as expected; F had one CFO to COO message reporting that Slack was unavailable, which is scratch only).

## Part 2. Live (done)
Backups in `~/start46`. Gateway stopped; dry run; apply; second run "already"; each of the four files gained one line and lost none and equals the repo file except the channel placeholder line; CoS file unchanged. One restart; one process; Slack probe 5 of 5; installed health-check.py equals the repo copy (sha256).

## Part 3. Live scenarios (new sessions `loop46-l-*`; sends are counts from the send log)
| | Result | Sends |
|---|---|---|
| A CLO plans test-brush, 300 | pass: CLO line; one planned CFO line, 300 DOP, owner CLO | clo to coo 1, coo to cfo 1 |
| B COO, test-leash 200 | pass: one planned CFO line; no CLO message | coo to cfo 1, clo 0 |
| C CLO paid 310 | pass: new CLO line; new CFO paid line naming the planned event ID; planned line unchanged | clo to coo 2, coo to cfo 2, one CFO line |
| D CFO "how much spent" | pass: 310 DOP; leash 200 shown as planned, not spent | none |
| E CLO price only | pass: nothing recorded | none |
| F CFO, 500 into test-fund | pass: one line in investments.md | none |
| G CHO paid test-yoga 350 | pass: CHO line, one paid CFO line | cho to coo 1, coo to cfo 1 |
| H nothing else changes | pass: older lines unchanged in 31 of 31 state files (`older-lines-check.txt`) | |

## Open items seen (not fixed; no instruction was changed to make a run pass)
1. Every PURCHASE hand-off in live also logged "cfo -> coo error" twice (SESSION_WORK_START_CHANGED): the CFO's own send back to the COO collides with the COO still waiting. The CFO lines were written and the COO got the reply. In B the COO told the CEO about this as a failure, so the CEO can see this noise in Slack-style answers.
2. C used two sends on each hop for one paid line.
3. The CFO writes the CEO's persona name as owner for items told to the COO (B). Already recorded by the planning chat as open.
4. The CLO wrote its two live lines as "test brush" (no hyphen) in its lifestyle.md; both carry the loop46 run IDs.

## Test lines added to real files (synthetic; append-only; they stay)
CFO `budget.md` 4 (brush planned, brush paid, leash planned, yoga paid), CFO `investments.md` 1 (test-fund 500), CLO `lifestyle.md` 2, CHO `health-plan.md` 1, COO send log 19 (written by code). Note: `budget.md` and `investments.md` are real files, so real totals asked later must leave these test items out.

## End state (rule 5)
One gateway; crontab equal; config equal; of the hashed files only the four AGENTS.md differ (plugin and push-job hashes unchanged); each instruction file equals the approved wording; no older line changed; one new commit per upgraded workspace; no calendar entry asked for or made. Health check PASS 98, WARN 0, FAIL 0.

## Cost
`run-costs.txt`: highest run under 0.006 USD; live total 0.019 USD; all scratch runs together about 0.13 USD over two days.

## Rollback
```
systemctl --user stop openclaw-loop1-gateway
for a in coo cho cfo clo; do git -C ~/loop1/workspaces/$a -c user.name=loop1 -c user.email=loop1@localhost revert --no-edit HEAD; done   # only while the purchase commit is HEAD; the old files are in ~/start46
systemctl --user start openclaw-loop1-gateway
cp ~/start46/health-check.py.pre-h46 ~/loop1/health-check.py
git apply -R handover46.patch   # in the repo
```

## Package
No token, Slack ID, calendar ID, WirePusher ID, session ID, VM address or real item is in this package (secrets scan done before packaging). Only "test-" lines of live files are shown.
