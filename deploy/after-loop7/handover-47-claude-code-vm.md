# Handover 47 to Claude Code on the LifeOS VM (existing calendar events become non-blocking: APR-0149)

Same Claude Code as handovers 1 to 46. The CEO decided (APR-0149) that the events already in the TEST calendar become non-blocking (free) like every new one. Pull first: `cd ~/lifeos-ro && git pull -q` (expect "APR-0149" near the end of decisions/APPROVALS.md; if not, stop and tell the CEO). If the pull complains about modified gcal scripts, run `git checkout -- scripts/gcal/gcal_busy.py scripts/gcal/gcal_common.py scripts/gcal/gcal_sync.py` first (check git diff is only those). Scratch copy `~/work47`. Return ONE patch `~/handover/handover47.patch` (git add -A; git diff --cached --binary; no commit, no push; exclude contracts/registry/artifacts.yaml), `~/handover/REPORT-47.md`, and `~/handover-47.tar.gz` containing ONLY the report, the patch and ~/handover/h47/ (move old files in ~/handover aside first, do not delete them).

## How to talk to the CEO
One step at a time; say which machine; exact text; what he should see. Never ask for a secret; never print a token.

## IMPORTANT: real data
Titles, times, event IDs and contents of the real calendar and journal are real data: counts only (how many events, how many changed, by flag), never names, times or IDs in the report, the repo or your tool output. Never print ~/loop1/gcal-sync/env, tokens or Slack IDs. The calendar is the TEST calendar only.

## Hard limits
1. Allowed live changes, only these: (a) the pull (this installs the new job code, as in handover 44); (b) ONE run of the new reconcile command against the TEST calendar; (c) the journal lines the push job appends for that run (the job's own lines, status pushed, nothing edited). No gateway stop, no agent instruction, no config, no crontab change except pausing the sync line during step 3 and putting the identical line back (crontab equal before and after, diff in the evidence).
2. The reconcile changes ONLY the free or busy flag of events that carry the push job's hidden key. It never changes a title, time, description, place or date; never creates or deletes an event; never touches an event without the hidden key (those are only counted). The delete gate (APR-0100) is not touched.
3. No secrets or IDs in ~/handover or the repo. Straight quotes only. Cited APR numbers must exist (APR-0149 does).
4. TIME WINDOW: do the live run between 06:00 and 23:00 AST, not across the five-minute cron tick (pause the line as in handover 44).

## The change (repo, then scratch, then live)
In ~work47: a new option of scripts/gcal/gcal_sync.py, `--reconcile-flags` (dry run by default; `--apply` to change; TEST calendar only, the calendar resolution that exists today). For each journal entry whose latest state is pushed and whose detail holds a Google event ID: the wanted flag is block_flag(entry) (opaque only when the detail carries block=busy, else transparent), the same rule the push job uses for a new entry (APR-0146). Use the existing gb.set_transparency (it refuses an event that does not carry this entry's hidden key). Report per run only counts: entries looked at, already right, changed to free, changed to busy, refused (no key or key mismatch), not found in Google. Record each change in the journal the way a flag change on a move is recorded today (one pushed line with the push job's name; nothing edited); if that does not fit, record nothing in the journal and say so. High-privacy (busy-title) events: flag follows the same rule; their title stays busy.
Tests (unit, in the style of tests/unit/test_gcal_nonblocking.py): dry run changes nothing; apply changes only the flag; already-right events are not patched (no API write); a block=busy entry stays opaque; a refused key mismatch changes nothing; second run changes 0; the dry run is the default. Strict suite `python -X dev -W error -m unittest discover -p "test_*.py"` and the validator must pass.

## Part 1. Scratch
A fake Google service (no network, as in the existing tests) with a mix of events (opaque, transparent, keyed, unkeyed, busy-title): dry run, apply, second run. Evidence in ~/handover/h47/.

## Part 2. Live
1. Counts before: events in the TEST calendar by flag (opaque, transparent) and how many carry the hidden key; journal entries by latest status (counts only); how many journal entries are all-day (start and end both 00:00) and, for those, the count by latest status (pushed, conflict, requested, failed). The last count tells the CEO whether a vacation request ever reached the journal as a conflict; say only the counts.
2. Dry run of the reconcile: the counts it would change.
3. Pause the sync cron line; run the reconcile with --apply once; put the line back (crontab diff empty).
4. Counts after: every event that was opaque and has no block=busy entry is now transparent; the totals of events, titles, start and end times are equal before and after (compare by a hash of title plus times per event, kept only as hashes in the evidence; no names).
5. Second run: 0 changes. Wait for one normal cron tick and show the job log line (counts only): no event changed, no new event created.

## Rollback (in the report)
Setting the flags back is a second reconcile with the old flags: say how (the evidence holds the count only, so rollback means: events that were opaque are not recorded by ID in the repo; keep the list of event IDs that were changed in ~/start47/changed-ids.txt on the VM only, never in ~/handover, so the CEO can have them put back). Revert the repo patch.

## Report (REPORT-47.md)
Per part: done, files, results with raw counts in ~/handover/h47/, the crontab diff, the cost (no model runs are needed; say 0). A plain statement that no token, ID, title or time is in the package. Secrets scan before packaging. `tar czf ~/handover-47.tar.gz -C ~ handover`.
