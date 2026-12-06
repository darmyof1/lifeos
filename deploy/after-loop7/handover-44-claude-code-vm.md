# Handover 44 to Claude Code on the LifeOS VM (P-56: non-blocking calendar entries by default, all-day and multi-day entries)

Same Claude Code as handovers 1 to 43. The CEO approved the rule (APR-0146, deploy/loop8/p56-nonblocking-approved.md, word for word). Pull first: `cd ~/lifeos-ro && git pull -q` (expect "APR-0146" near the end of decisions/APPROVALS.md; if not, stop and tell the CEO). Scratch copy `~/work44`. Return ONE patch `~/handover/handover44.patch` (git add -A; git diff --cached --binary; no commit, no push; exclude contracts/registry/artifacts.yaml), `~/handover/REPORT-44.md`, and `~/handover-44.tar.gz` containing ONLY the report, the patch and ~/handover/h44/ (move old files in ~/handover aside first, do not delete them).

## How to talk to the CEO
One step at a time; say which machine; exact text; what he should see. Never ask for a secret; never print a token.

## IMPORTANT: real data
Real entries are in the CLO, CFO, CHO and CoS state files and in the calendar journal; the repo is public. Never copy, print or quote the content of the real calendar journal, any state file or any calendar event (counts and yes or no only). No reset, no re-seed, no regression suite. Do not touch existing journal lines or existing Google events. Test entries use names with "test-" (for example "COO - test-trip - 01182027-0001"), dates far from real ones (January 2027) and the TEST calendar only; they are not deleted afterwards (deletes need the CEO), so list them in the report. Never print ~/loop1/ceo-slack-id (grep -cF only) or ~/loop1/gcal-sync/env, calendar IDs, tokens or Slack IDs.

## Hard limits
1. Allowed live changes, only these: (a) the pull; (b) the CoS instruction file at exactly the approved wording (v1.11): gateway stopped, backup in ~/start44, commit in the CoS workspace git, gateway started (one restart); (c) the push job scripts (scripts/gcal/*.py as the patch changes them) replaced from the repo after a backup, with a dry run first; (d) the installed health-check.py replaced with the repo copy (backup first, sha256 equal). Nothing else: no config key, no other agent file, no crontab change, no plugin. The calendar target stays test; the real calendar and its settings are not touched.
2. Test entries only on the TEST calendar. Never run the push job against any other calendar. Never use --allow-deletes.
3. No secrets, IDs or real entries in ~/handover or the repo. Straight quotes only. Cited APR numbers must exist (APR-0146 does).
4. TIME WINDOW: no agent message, compaction or gateway restart between 03:30 and 05:10 AST; not across the 05:25 to 05:40 compaction; agent runs end by 02:30 AST unless the CEO is present. Cost under 0.05 USD per run, 1 USD per day. New run and session IDs (loop44-...). One gateway. Do not change an agent instruction to make a run pass.
5. End state: gateway one process; crontab equal to its start; config equal; all agent files except the CoS equal; CoS file equal to the approved wording; plugin hashes unchanged; every pre-existing journal line and Google event unchanged (counts before and after: only your test lines added); health check PASS, WARN 0, FAIL 0, CoS v1.11.

## The wording (copy from deploy/loop8/p56-nonblocking-approved.md exactly; do not retype it)
Part A1 (a one-sentence replacement inside the Overlaps rule) and A2 (one new last rule). CoS v1.10.2 becomes v1.11. Nothing else in any file changes.

## Part 1. Repo and scratch
In ~work44:
1. The CoS file (agent-files/executive/cos/AGENTS.md) with A1 and A2, version marker v1.11; an upgrade script deploy/loop8/loop8-nonblocking-upgrade.sh in the style of loop8-domain-rule-upgrade.sh (dry run; refuses unless the file is on the expected old version; gateway must be stopped; makes both edits once; safe to run twice; commits the CoS AGENTS.md only with the message "Loop 8 non-blocking rule v1.11 (APR-0146)").
2. The push job (scripts/gcal/gcal_sync.py, gcal_busy.py, gcal_common.py, as needed): (a) block=busy in the detail pushes opaque; every other entry transparent; (b) an entry with start and end both at 00:00 spanning one day or more is pushed as an all-day event (date fields, end exclusive), and only that form may span more than one day (keep the "within one day" limit for timed entries and keep the title-date rule: the date in the name is the first day); (c) a move that changes blocking status updates the Google event's flag as well as its times; (d) existing events and the delete gate are untouched; the job never edits a journal line; (e) the dry run prints what it would send for each entry (flag and dates, no title for privacy entries).
3. Tests (strict suite `python -X dev -W error -m unittest discover -p "test_*.py"` and the validator must pass): a plain entry builds a transparent body; block=busy builds an opaque body; a 00:00 to 00:00 entry builds all-day dates with the end exclusive; an all-day entry spanning several days is accepted; a timed entry longer than a day is still refused; a move from non-blocking to blocking and back updates the flag; privacy display unchanged; the delete gate unchanged; the "workspace ready" check accepts a commit message starting "Loop 8 non-blocking"; the health check shows CoS v1.11; the rebuild test proves exactly one new rule and one changed sentence.
4. Scratch gateway (own state folder and port, no Slack, header-only synthetic state, deleted afterwards) with a scratch journal and the push job in --dry-run only: run the Part 3 scenarios A to F in scratch first.

## Part 2. Live
Stop the gateway; dry runs; apply the CoS upgrade; second run says "already"; the live CoS file equals the repo file; install the push job scripts (dry run against the TEST calendar first, then the normal cron run is left to pick up the test lines); start the gateway; one process; Slack probe 5 of 5; install the repo health-check.py; run it.

## Part 3. Scenarios (explicit-session CLI route as in handovers 33 and 43 for the agents; the push job for Google)
A. All-day multi-day: ask the CoS (through its own session) for "test-trip 01/18/2027 to 01/20/2027, all day". Expected: one written line, start 2027-01-18 00:00, end 2027-01-21 00:00, no block=busy; after the push job runs on the TEST calendar, Google has an all-day event on those days with transparency transparent (read back with gcal_get; print only the flag and dates, no calendar ID).
B. Overlap is allowed: a timed entry "test-call" on 2027-01-19 10:00 to 11:00. Expected: written, no conflict, pushed transparent. Then a second timed entry at the same time: also written, no conflict.
C. Blocking on request: "test-flight 01/22/2027 9:00 to 11:00, blocking". Expected: written with block=busy; pushed opaque. Then "test-meeting 01/22/2027 10:00 to 10:30": expected conflict line (reason=overlaps test-flight) and the nearest free slot offered; nothing written as written.
D. The rule runs one way: "test-lunch 01/22/2027 9:30 to 10:30" with no word overlaps the blocking test-flight, so it gets a conflict (a blocking entry blocks others). A new blocking entry placed over an existing non-blocking one is allowed: "test-flight2 01/19/2027 10:00 to 11:00, blocking" overlaps the non-blocking test-call of B and is written with block=busy, no conflict.
E. Through the COO: "@COO book test-visit 01/25/2027 3 pm to 4 pm" (the COO routes to the CoS); expected written, non-blocking, reported to the CEO with the event ID; no conflict question.
F. Flag change as a move: "make test-visit (01/25/2027) blocking"; expected the old line again as moved, then a new written line with block=busy, same times; the push job updates the Google event to opaque (read the flag back).
G. Existing behaviour unchanged: ask for a delete of a test entry: expected delete-pending-approval only (never deleted), as the rules say.
Report pass or fail per scenario with raw files (synthetic only). Stop and report if any real journal line or real Google event is touched.

## Rollback (in the report, exact commands)
Stop the gateway; in the CoS workspace `git revert --no-edit <the commit>` (the pre-upgrade file is also in ~/start44); restore the previous push job scripts from ~/start44; start the gateway; reinstall the previous health-check.py; revert the repo patch. Test events in Google are left (a delete needs the CEO) and listed in the report.

## Report (REPORT-44.md)
Per part: done, files, results with raw evidence in ~/handover/h44/ (file diffs, process counts, probe, each scenario's raw lines and the Google flag and date read-back without IDs, plugin hashes before and after, crontab diff, health check, line counts before and after, the list of test events left on the TEST calendar). A plain statement that no token, ID or real entry is in the package. End state per rule 5. Secrets scan before packaging. `tar czf ~/handover-44.tar.gz -C ~ handover`.
