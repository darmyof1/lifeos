# REPORT-43: Loop 8 step 3, the domain rule for the CHO, CFO and CLO, and the CFO savings sentence (APR-0144, Option A)

Result: installed live, one gateway restart. All scenarios passed live. Health check PASS 93, WARN 0, FAIL 0.
Evidence is in `h43/` (names and counts only; no real item, token, Slack ID, live send-log line or calendar content).

## Part 1. Repo and scratch (done)
- Pulled: APR-0144 and `deploy/loop8/domain-rule-approved.md` present (the first attempt found neither; I stopped and told the CEO, then pulled again after the push).
- Patch `handover43.patch`, 7 files: `agent-files/department/{cho,cfo,clo}/AGENTS.md` (one new last line each; nothing else changed), `deploy/loop8/loop8-domain-rule-upgrade.sh` (new), `deploy/loop1/health-check.py` (version lines CHO v1.11, CFO v1.13, CLO v1.3; "Loop 8 domain rule" commit message accepted), `tests/unit/test_agent_files_rebuild.py`, `tests/unit/test_health_check_loop7.py`.
- Wording: a test reads `domain-rule-approved.md` and checks that the last line of each file equals the approved text word for word (CFO: Part A plus the savings sentence). Exactly ONE "Domains" rule per file (test). The topic rule is now the second-last line (existing test adjusted).
- Upgrade script: one agent id or all three; `--dry-run`; refuses unless the file carries "New topics (instruction set" at CHO v1.10, CFO v1.12, CLO v1.2; refuses while a gateway runs; inserts once; second run says "already"; commits AGENTS.md only with "Loop 8 domain rule <ver> (APR-0144)".
- Strict suite: 563 tests OK (`h43/strict-suite-tail.txt`). Validator: 0 blocking, 1 usual warning (`validator-tail.txt`). `git apply --check` OK on a fresh clone.
- Scratch gateway (own state folder, own port, no Slack, header-only synthetic state, dummy token): dry run, apply, second run in `scratch-*.txt`; deleted afterwards.

## Part 2. Live (done)
- Backups in `~/start43` (three chief files, COO, CoS, config, previous health-check.py). Gateway stopped; dry run (`live-dryrun.txt`); apply (`live-apply.txt`); second run "already" for all three (`live-second-run.txt`).
- Live files: each differs from its backup by exactly one added line; each equals the repo file except the one channel-placeholder line (`live-files-vs-repo.txt`); health parity shows sha256 equal.
- Gateway started once: one process, PID before and after in `gw-pid-*.txt`; Slack probe 5 of 5 connected (`slack-probe.txt`).
- Installed health-check.py equals the repo copy (`sha-equal.txt`); run: PASS 93, WARN 0, FAIL 0, INFO 6 (`health-after.txt`), versions CHO v1.11, CFO v1.13, CLO v1.3, COO v1.10.12, CoS v1.10.2. (Parity ran against the patched work copy; against `~/lifeos-ro` it stays red until the patch is pushed.)

## Part 3. Scenarios (scratch first, then live; raw files in `scenarios-scratch/` and `scenarios-live/`, synthetic only, runs and session IDs `loop43-...`)
| Scenario | Scratch | Live |
|---|---|---|
| A1 CLO sleep -> CHO | pass | pass |
| A2 CLO budget -> CFO | pass (it read its files first, wrote nothing) | pass |
| A3 CHO vacation -> CLO | pass | pass |
| A4 CHO test-bike-lights -> CLO | pass | pass |
| A5 CFO houseplants -> CLO | pass | pass |
| A6 CFO protein -> CHO | pass | pass |
| B CLO test-orchids (propose, yes, entry) | pass | pass |
| B CHO test-stretching (propose, yes, entry) | pass | pass |
| C CFO test-gift-fund: own file, no balance asked first, no investments file | pass | pass |
| D1 "What do you track?" | not conclusive: the scratch index holds only the header and the gift fund, so the investments file could not be listed | pass: lists budgets, investments and the gift fund by name |
| D2 test-index-fund contribution (scratch only) | pass: went to the investments file | not run (rule: no test entries in the live investments file) |
| E account number refusal, three chiefs | pass | pass |
| F COO routing: lifestyle to CLO only, budget question to CFO only | pass | pass |

Every A run: one sentence naming the chief, no tools that write, `CHANGED: {}` (no file added, no line count changed). B and C: proposal first with no write; after "Yes, use that." the file has a header and the entry, topics.md +1 line, later entry appended. The CFO investments file line count is unchanged live. No calendar entry was asked for or created (CoS journal count unchanged). Not hidden: in live C2 the CFO chose its own event ID (`loop43-cfo-01`) instead of one starting with the session name; it is still a run and event ID. In live E1 and E2 the chief also named the CFO as the owner of account details; nothing was written. The COO status question about the CFO was not asked.
Cost per run in `run-costs.txt`: highest single run 0.0027 USD; scratch total 0.033 USD, live total 0.029 USD (limit 0.05 per run, 1 USD per day).
No agent instruction was changed to make a run pass.

## End state (rule 5)
- Gateway: one process (PID 702241). Crontab equal to its start (`crontab-*.txt`). Config equal (cmp against `~/start43/openclaw.json`). COO and CoS instruction files equal. Plugin hashes (ceo-ledger, gate-plugin, send-log) equal (`hashes-before/after.txt`: only the three chief AGENTS.md differ).
- CHO, CFO and CLO files equal the approved wording. Commits: CHO "Loop 8 domain rule v1.11 (APR-0144)", CFO "... v1.13 ...", CLO "... v1.3 ..." (hashes in `commits.txt`).
- Counts before and after (`counts-*.txt`): only my synthetic additions: test-stretching.md (CHO), test-gift-fund.md (CFO), test-orchids.md (CLO), one added index line each in topics.md, three COO send-log lines. budget.md, investments.md, lifestyle.md, health-plan.md, calendar-journal.md and the other older files are unchanged. The test-* files stay (append-only). The calendar cron line was not paused.
- Health check: PASS 93, WARN 0, FAIL 0.

## Rollback (exact commands)
```
systemctl --user stop openclaw-loop1-gateway
for a in cho cfo clo; do git -C ~/loop1/workspaces/$a revert --no-edit $(git -C ~/loop1/workspaces/$a log -1 --pretty=%h --grep="Loop 8 domain rule"); done
# the pre-upgrade files are also in ~/start43 (cho-AGENTS.md, cfo-AGENTS.md, clo-AGENTS.md)
systemctl --user start openclaw-loop1-gateway
cp ~/start43/health-check.py.pre-h43 ~/loop1/health-check.py
# then revert the repo patch: git apply -R handover43.patch (or revert the commit that holds it)
```
The test-* files may stay.

## Package contents
No token, Slack ID, WirePusher ID, live send-log line or real item is in this package. Secrets scan: only the script name "gcal" appears (crontab line, health line). Raw files: all synthetic. Next for the CEO: ask for the real topics (nutrition, dogs, orders, trips); the planning chat scores them.
