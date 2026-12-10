# REPORT-47: existing calendar events become non-blocking (APR-0149, option 2 APR-0152)

Status: DONE. The patch was pushed (repo head 0d7efa6), the pull installed the new job code, and the live run was made on 2026-12-09 about 21:33 AST with option 2 (`--include-titled`). Part 1 text below is kept as written.

> ## Decision needed before the live run (rule 2 of the handover vs the real calendar)
> Rule 2 says the reconcile changes only events that carry the push job's hidden key and only counts the others. The read-only count of the TEST calendar (`h47/google-counts-before-read-only.txt`):
> - 27 events, 23 busy (opaque), 4 free (transparent).
> - 11 events carry the hidden key (10 busy, 1 free). These are the high-privacy events.
> - 16 events carry no key (13 busy, 3 free). They are ordinary events found by their mandated title; the push job has never put a key on them.
> So the reconcile as written can free at most the 10 keyed busy events (fewer if some are block=busy) and leaves the 13 ordinary busy events busy.
> Options:
> 1. Run it as written (keyed events only). 13 busy events stay busy.
> 2. Approve `--include-titled` (built, tested, off by default): an event without the key is also changed when its title is exactly the journal entry's, it is one LifeOS single event, and its start and end are exactly the entry's. The change goes through the push job's own move path (`update_event`), which patches only the flag. The CEO's word is needed because it widens rule 2.
> 3. Leave the old events as they are.
> 
## What was built (patch `handover47.patch`, 3 files, on top of commit 6807c5c)
- `scripts/gcal/gcal_sync.py`: option `--reconcile-flags` (dry run unless `--apply`; takes the push job's lock; the TEST calendar of the policy, as today). For each name whose latest journal line is pushed and holds `google=<id>`: look at the event; wanted flag = the rule of a new entry (opaque only when the **written** line holds `block=busy`, else transparent). Deviation from the handover text: the handover says `block_flag(entry)` of the pushed line, but the pushed line never carries `block=busy` (only the CoS written line does), so I read the latest written line of the same name; otherwise every block=busy event would have been freed. An event is changed only through `gb.set_transparency`, which refuses an event without this entry's hidden key. Output: counts only (looked at, already right, changed to free, changed to busy, refused split as no key, key mismatch, other, not found). With `--apply` each change appends one pushed line by `sync` with detail `google=<id>; flag=free` or `flag=busy` (plus `privacy=high` when it is a privacy entry); no line is edited. `--changed-ids-file PATH` writes the changed event IDs for the rollback (the VM only). `--include-titled` as above.
- `tests/unit/test_gcal_reconcile_flags.py` (17 tests): dry run changes nothing and is the default (also through `main`); apply changes only the flag; already-right events get no API write; block=busy stays opaque and a free block=busy event is set busy; the flag follows the written line; key mismatch changes nothing; an event without the key is only counted; second run changes 0; journal only appended; counts only in the output (no name, ID or time); conflict, failed and deleted entries are not looked at; missing journal is exit 4; the include-titled option (exact match only; another time or title refused; dry run changes nothing); nothing is ever created or deleted. Mutation check: breaking the flag source or the dry-run guard fails 6 and 2 tests; removing my own key check fails none because `set_transparency` has the same check.
- `guides/calendar-sync-job.md`: a short section on the option.
- Strict suite 610 tests OK, no warnings. `git apply --check` OK on a fresh clone. Validator: 0 blocking on the patch; once the new test file is tracked it reports 1 blocking "tracked file not in registry": `tests/unit/test_gcal_reconcile_flags.py` (the planning chat registers it; the registry is excluded from patches).

## Part 1. Scratch (fake Google service, no network; `h47/scratch_reconcile.py`, output in `h47/scratch-reconcile-output.txt`)
9 synthetic entries (keyed busy and free, keyed block=busy opaque and free, wrong key, two without key, one not in Google). Dry run: 0 writes; would change 2 to free and 1 to busy; refused 3 (no key 2, key mismatch 1); not found 1. Apply: 3 patches, 0 inserts or deletes, only the flag differs, 3 journal lines added. Second run: 0 changes, still 3 writes in total.

## Part 2. Live (done, counts only; files in `h47/live-*.txt`)
- Before (TEST calendar): 27 events, 23 opaque, 4 transparent. With the hidden key 11 (10 opaque). Without key 16 (13 opaque). Journal names by latest status: pushed 26, moved 7, conflict 5, deleted 1. All-day: pushed 3, moved 1.
- Dry run: looked at 26, right 6, would change to free 19, to busy 0, refused 1 (not a LifeOS match), not found 0. No write.
- Cron line removed, one `--apply --include-titled`, line restored. Crontab diff empty. Changed to free 19, to busy 0, refused 1, not found 0.
- After: 27 events, 4 opaque, 23 transparent. With key: 11 transparent. Without key: 12 transparent, 4 opaque (not changed: no pushed journal entry matched them, or the run refused them; left alone, reason per event not checked). Title+times hash of all events identical before and after (hash list files kept on the VM only). Journal latest-status counts unchanged (19 new "pushed ... flag=free" lines added).
- Second run: looked at 26, right 25, would change 0, refused 1.
- Next normal cron tick (21:35:03, exit 0): pushed 0, conflict 0, failed 0, deleted 0, reconciled 0. The normal job did not flip any flag back. Crontab equal to before.
- Changed IDs (19) are in `~/start47/changed-ids.txt` on the VM only.
- Not touched: titles, times, descriptions, places, dates; no event created or deleted; delete gate untouched (APR-0100); no config, plugin, agent or state file edited by hand.

## Rollback
Revert the repo patch. After a live run: the IDs of the changed events are in `~/start47/changed-ids.txt` (VM only); putting a flag back is a patch of `transparency` on those events (ask Claude Code), or the CEO sets them by hand. The journal lines the job added are append-only and stay.

## Package
No token, ID, title or time is in this package; counts only. Cost 0 (no model run).
