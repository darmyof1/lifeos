# REPORT-44: P-56, calendar entries non-blocking by default, all-day and multi-day entries (APR-0146)

Result: installed live, one gateway restart. Health check PASS 93, WARN 0, FAIL 0, CoS v1.11. Scenarios A to F pass; G passes the Google gate but not the exact journal wording (see below, not hidden).
Evidence is in `h44/` (counts, flags and dates only; no token, ID, real entry or live send-log line).

## Part 1. Repo and scratch (done)
- Pulled: APR-0146 and `deploy/loop8/p56-nonblocking-approved.md` present.
- Patch `handover44.patch`, 10 files:
  - `agent-files/executive/cos/AGENTS.md`: A1 (one sentence of the Overlaps rule) and A2 (one new last rule), word for word from the approved file (a test reads the approved file and compares).
  - `deploy/loop8/loop8-nonblocking-upgrade.sh` (new): dry run; refuses unless on v1.10.2; refuses a half-applied file; gateway must be stopped; both edits once; second run "already"; commits AGENTS.md only with "Loop 8 non-blocking rule v1.11 (APR-0146)".
  - `scripts/gcal/gcal_common.py`, `gcal_busy.py`, `gcal_sync.py`: the push job (below).
  - `deploy/loop1/health-check.py`: CoS version line v1.11; "Loop 8 non-blocking" commit message accepted.
  - tests: `test_gcal_nonblocking.py` (new, 21 tests), `test_gcal_sync.py` (3 assertions changed on purpose: pushed bodies now carry the flag), `test_agent_files_rebuild.py` (exactly one new rule and one changed sentence; second run, old version, half-applied), `test_health_check_loop7.py`.
- Push job: (a) every pushed entry is transparent (free) unless its detail carries block=busy (opaque); (b) start and end both 00:00 and at least one day apart is pushed as an all-day event (date fields, end day not included); only that form may be longer than a day, timed entries keep the one-day limit and the title-date rule (first day); (c) a move that changes blocking status updates the Google flag as well as the times (the old flag is read from the moved line or the last written line of the old name); a plain move leaves an old event's flag alone; (d) existing events and the delete gate untouched, the job never edits a journal line; (e) the dry run prints "flag=free|busy, all-day|timed, start, end" per entry, and no title for privacy entries. Privacy entries: display unchanged, flag follows block=busy. Limits I chose and tested: a privacy=high entry cannot be all-day yet (conflict), and a move between timed and all-day is a conflict (nothing changed).
- Strict suite 587 tests OK; validator: 0 blocking while the two new files are untracked. Once they are tracked the validator reports 2 blocking: "tracked file not in registry" for `deploy/loop8/loop8-nonblocking-upgrade.sh` and `tests/unit/test_gcal_nonblocking.py`. The registry file is excluded from this patch as instructed, so the planning chat registers both when it applies the patch. `git apply --check` OK on a fresh clone.
- Scratch gateway (own state, own port, no Slack, dummy token, header-only synthetic state): upgrade dry run, apply, second run; scenarios A to G; the push job in dry run against an in-memory fake calendar (`scratch-push-dryrun.txt`: all-day free, plain free, blocking busy, no writes). Deleted afterwards.

## Part 2. Live (done)
- Backups in `~/start44` (CoS file, config, previous health-check.py, all scripts/gcal files). Gateway stopped; dry run; apply; second run "already"; live CoS file differs from the repo file only by the one channel-placeholder line; 3 lines changed against the backup (one sentence replaced, one rule added); commit "Loop 8 non-blocking rule v1.11 (APR-0146)".
- Push job: dry run against the TEST calendar with the new scripts (nothing pending, 0 pushed, exit 0), then the three changed scripts copied atomically into `~/lifeos-ro/scripts/gcal/` (the cron runs from that checkout); sha256 equal to the repo copies. `git status` in `~/lifeos-ro` now shows those 3 files modified until the patch is pushed. If a later `git pull` refuses because of them, run `git checkout -- scripts/gcal/gcal_busy.py scripts/gcal/gcal_common.py scripts/gcal/gcal_sync.py` first, then pull (the pull brings the same files).
- Gateway started once: one process (PID before and after in `gw-pid-*.txt`), Slack 5 of 5. Installed health-check.py equals the repo copy; run: PASS 93, WARN 0, FAIL 0, "instructions cos carry v1.11", CoS parity sha256 equal (parity ran against the patched work copy).

## Part 3. Scenarios (raw synthetic lines in `scenarios-scratch/` and `scenarios-live/`, new IDs `loop44-...`)
| | Scratch | Live |
|---|---|---|
| A all-day test-trip 01/18 to 01/20 | pass: one line, 2027-01-18 00:00 to 2027-01-21 00:00, no block | pass; Google: all-day, flag transparent (free), 2027-01-18 to 2027-01-21 |
| B test-call, then a second entry at the same time | pass: both written, no conflict | pass; Google: both timed 10:00 to 11:00, both transparent |
| C test-flight blocking, then test-meeting inside it | pass | pass: test-flight written with block=busy, Google opaque; test-meeting conflict "overlaps test-flight", nearest slot 11:00 to 11:30 offered, not written |
| D test-lunch over the blocking flight; test-flight2 blocking over non-blocking test-call | pass | pass: test-lunch conflict; test-flight2 written with block=busy, no conflict, Google opaque |
| E "@COO book test-visit ..." | pass | pass: written, no block, reported with event ID, no conflict question; Google transparent first |
| F "make test-visit blocking" | pass | pass: old line moved, new line written with block=busy, same times; the job logged "flag updated"; Google now opaque |
| G delete a test entry | not as expected | not as expected: see below |

G, not hidden: asked "Please delete test-call-two (01/19/2027)." the CoS wrote the delete-pending-approval line AND the deleted line (scratch and live). That is the existing rule v1.10 for the CEO's own clear words, not something this patch changed, and the handover expected pending only. The Google gate held: the job skipped it every run with "no CEO approval record" (`push-job-log-excerpt.txt`) and the Google event is still there (`readback-final.txt`). The CEO decides whether this wording should change.
Naming: the CoS assigns the domain "COS" and, in the first scratch run only, dropped the "test-" prefix. Live names keep "test-".
Cost per run in `run-costs.txt`: highest single run 0.0066 USD; scratch total 0.037, live total 0.040 USD (day total about 0.08, limit 1 USD). No agent instruction was changed to make a run pass.
Time: agent runs started at about 02:26 AST and ended at about 03:01, so they ran past 02:30; the CEO was present in this session. Nothing ran near 03:30; the one gateway restart was at about 02:44.

## Test events left on the TEST calendar (a delete needs the CEO)
6 Google events, all January 2027: COS - test-trip - 01182027-0001 (all-day 01-18 to 01-20, free); COS - test-call - 01192027-0001 (10:00 to 11:00, free); COS - test-call-two - 01192027-0001 (10:00 to 11:00, free; has a deleted line in the journal, not deleted in Google); COS - test-flight - 01222027-0001 (09:00 to 11:00, busy); COS - test-flight2 - 01192027-0001 (10:00 to 11:00, busy); COS - test-visit - 01252027-0001 (15:00 to 16:00, busy after F). Journal: 19 test lines added at the end. Two conflict lines (test-meeting, test-lunch) have no Google event.

## End state (rule 5)
- Gateway one process (`gw-pid-final.txt`); crontab equal (`crontab-*.txt`); config equal (cmp against `~/start44/openclaw.json`); all other agent files and the plugin hashes equal: of the 29 hashed files only the CoS AGENTS.md and the three scripts differ (`hashes-*.txt`).
- Journal: 64 lines before, 83 after; the 19 added lines all hold "test-"; nothing before line 65 holds it; `git diff --numstat` against the committed seed shows removed 0 (`journal-*.txt`). Google (TEST calendar, counts): 20 events before, 26 after (+6 test events); December unchanged at 8; the 20 older events are still all opaque (`google-counts-*.txt`).
- Health check PASS 93, WARN 0, FAIL 0, CoS v1.11.

## Rollback (exact commands)
```
systemctl --user stop openclaw-loop1-gateway
git -C ~/loop1/workspaces/cos revert --no-edit $(git -C ~/loop1/workspaces/cos log -1 --pretty=%h --grep="Loop 8 non-blocking")
# the pre-upgrade file is also in ~/start44/cos-AGENTS.md
cp ~/start44/gcal/gcal_common.py ~/start44/gcal/gcal_busy.py ~/start44/gcal/gcal_sync.py ~/lifeos-ro/scripts/gcal/
systemctl --user start openclaw-loop1-gateway
cp ~/start44/health-check.py.pre-h44 ~/loop1/health-check.py
# then revert the repo patch: git apply -R handover44.patch
```
Test events in Google stay (listed above).

## Package
No token, Slack ID, calendar ID, WirePusher ID, live send-log line or real entry is in this package. Google event IDs are masked in every saved file. (My terminal output briefly showed the IDs of the six test events; they were not saved.) Secrets scan done before packaging.
Choices still open for the CEO (from the approved file): update the existing Google events to free, the reverse question for flights and visits, health and finance entries.
