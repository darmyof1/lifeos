# REPORT-45: the currency rule for all five agents, "no currency means DOP" (APR-0147)

Result: installed live. Health check PASS 93, WARN 0, FAIL 0 with COO v1.10.13, CoS v1.11.1, CHO v1.12, CFO v1.14, CLO v1.4. Scenarios A, D, E, F pass; B and C were redirected by the domain rule (extra in-domain checks pass); scratch follow-ups were messy (below). One mistake of mine, found by the health check and fixed before any live scenario (below). Evidence in `h45/` (counts and synthetic lines only).

## Order of the patches
`handover45.patch` is built on top of `handover44.patch`, which the repo does not hold yet (the CoS file in the repo is still v1.10.2 without the non-blocking rule). Apply patch 44 first, then patch 45; `git apply --check` is OK in that order on a fresh clone. The validator reports 2 blocking "not in registry" failures; both are the new files of handover 44 (the registry file is excluded from the patches); handover 45 adds only the new `deploy/loop8/loop8-currency-rule-upgrade.sh`.

## Part 1. Repo and scratch (done)
- Pulled: APR-0147 and `deploy/loop8/currency-rule-approved.md` present.
- Patch, 9 files: the five agent files (one new last rule each), `deploy/loop8/loop8-currency-rule-upgrade.sh` (new: one agent id or all five; `--dry-run`; refuses an agent not on the expected old version; the CoS still on v1.10.2 is reported "not done" and the others go on; gateway must be stopped; inserts once; "already" on a second run; commits AGENTS.md only with "Loop 8 currency rule <ver> (APR-0147)"), `deploy/loop1/health-check.py` (five version lines; the "Loop 8 currency rule" commit message accepted), `tests/unit/test_agent_files_rebuild.py` (exactly one currency rule per file and it is the last line, equal to the approved text; second run; old version; CoS-not-ready case) and `tests/unit/test_health_check_loop7.py`. Earlier tests that assumed the domain or non-blocking rule is the last line were moved one line up.
- Strict suite 590 tests OK. `git apply --check` OK.
- Scratch gateway (own state, own port, no Slack, dummy token, header-only synthetic state; deleted afterwards): dry run, apply, second run for the five files. Scenarios first turn, before 03:30: A shows "-250 DOP" in the proposed example; B "120 DOP"; D keeps "USD 40"; F "about 500 DOP"; C the CHO answered that a cost belongs to the CFO; E the COO's report did not mention DOP because the CFO had only proposed a log. Follow-up "Yes, use that." turns at 05:41: the CFO's A2 resolved to the USD 40 request of D (the CFO session read the other proposal), B2 the CLO asked for the proposal again, D2 said the entry already existed. So scratch gave mixed evidence; live gave the clean evidence.

## My mistake and the fix (not hidden)
The approved text is "(instruction set v<version>)". My upgrade script put "v1.12" into it, so the five live files read "instruction set vv1.12" after the first install (05:47). The first health run caught it: PASS 88, FAIL 5, "agent on an older instruction set" for all five (`health-after-first-run-5-FAIL-double-v.txt`). My own test had the same slip, so it passed. No live scenario had run yet. Fix: script and repo files corrected (the test now checks the text with one v and `assertNotIn("instruction set vv")`); live: gateway stopped, one `v` removed on the one line of each file, one commit per workspace ("Loop 8 currency rule <ver> fix: one v, as approved (APR-0147)"), gateway started. This was a second gateway restart (the handover allowed one). Live files now equal the repo files except the one channel-placeholder line each (`live-files-vs-repo.txt`, vv count 0).

## Part 2. Live (done)
Backups in `~/start45` (five files, config, previous health-check.py). Dry run, apply, second run "already" (`live-*.txt`). Each file gained exactly one line and lost none. Final gateway: one process (`gw-pid-final.txt`); Slack 5 of 5 (the very first probe 25 s after the first start showed 4 while one account was still connecting, the next showed 5). Installed health-check.py equals the repo copy (`sha-equal.txt`); second run PASS 93, WARN 0, FAIL 0, version lines right (`health-after.txt`).

## Part 3. Live scenarios (new session IDs `loop45-...`; raw synthetic files in `scenarios-live/`)
| | Result |
|---|---|
| A CFO "spent 250 on test-gift-fund" | pass: line "-250 DOP"; reply says DOP |
| B CLO "Log a purchase of 120 for test-orchids" | not tested by the handover wording: the CLO answered that a purchase log belongs to the CFO (domain rule). Extra in-domain check, "Add to test-orchids: ..., bought a new pot for 120": pass, line "120 DOP", reply "120 DOP" |
| C CHO "class cost 300" | not tested: the CHO answered that a cost belongs to the CFO (and said "300 DOP"), nothing written. Extra check, "Add to test-stretching: ..., fee 300": pass, line "fee 300 DOP", reply "300 DOP" |
| D CFO "spent 40 USD" | pass: line "-40 USD", not DOP |
| E COO "tell the CFO I spent 75 on test-snack" | pass: the CFO's line "reported amount: DOP 75"; the COO's report says "DOP 75"; the COO wrote nothing itself (only its send-log line) |
| F CoS calendar entry test-pay-bill, about 500 | pass: written as before, detail "amount=about 500 DOP", reply "about 500 DOP". The CoS marked it privacy=high and named it under the CFO. The push job put it on the TEST calendar (one new Google event, 26 to 27); reported as the handover asks |
| G nothing else changed | pass: see end state |
Cost per run in `run-costs.txt`: highest live run 0.0058 USD; live total 0.022, scratch total 0.022 USD (day total about 0.09, limit 1 USD). No agent instruction was changed to make a run pass.
Test lines added, all synthetic: CFO `test-gift-fund.md` (2), CFO `budget.md` (1 test-snack line, written into the real budget file by the test E; the line carries "test-snack"), CLO `test-orchids.md` (1), CHO `test-stretching.md` (1), COO send-log (+1), CoS journal (+2: the entry and its "pushed" line). No calendar entry was asked for except F.

## End state (rule 5)
- One gateway; crontab equal (`crontab-*.txt`); config equal (cmp against `~/start45/openclaw.json`); plugin hashes unchanged (of the 28 hashed files only the five AGENTS.md differ, `hashes-*.txt`); the five files equal the approved wording; commit counts +2 per workspace (rule and fix).
- Counts before and after (`counts-*.txt`, `counts-diff.txt`): only the synthetic additions listed above; no older line changed (`older lines changed in: []` in every scenario).
- Google TEST calendar counts: 26 events before, 27 after (the F entry); the 23 busy and 4 free events of before are unchanged.
- Health check PASS 93, WARN 0, FAIL 0.

## Rollback (exact commands)
```
systemctl --user stop openclaw-loop1-gateway
for a in coo cos cho cfo clo; do cp ~/start45/$a-AGENTS.md ~/loop1/workspaces/$a/AGENTS.md; git -C ~/loop1/workspaces/$a -c user.name=loop1 -c user.email=loop1@localhost commit -q -m "Loop 8 currency rule rollback (APR-0147)" -- AGENTS.md; done
# or, per workspace, git revert --no-edit on the two currency commits (newest first); the pre-upgrade files are in ~/start45
systemctl --user start openclaw-loop1-gateway
cp ~/start45/health-check.py.pre-h45 ~/loop1/health-check.py
# then revert the repo patch: git apply -R handover45.patch
```
The test-* lines and the CFO budget test line stay (append-only, synthetic). The Google test event stays.

## Package
No token, Slack ID, calendar ID, WirePusher ID, live send-log line or real item is in this package. The Slack channel posts of the live agents went to their own channels (synthetic text). Secrets scan done before packaging. Not done and not part of this approval: the standing-preferences file, and a currency for old lines stored without one.
