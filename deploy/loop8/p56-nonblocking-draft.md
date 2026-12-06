# P-56 draft: trips and whole-day entries that do not block other events (DRAFT, waits for the CEO)

Why: on 2026-12-06 the CEO asked for a trip (a resort, Dec 14 to 18) to sit in the calendar without blocking anything else, and for the agents to notice when a timed event is something that can be done alongside other things. Today the CoS flags any overlap as a conflict (S-08, APR-0092), the push job writes every event as busy, and it accepts only one day at most (scripts/gcal/gcal_sync.py, gcal_busy.py). So a multi-day block cannot be pushed, and if it could it would block everything. The TEST calendar only; the real calendar stays unauthorized.

## Part A. The rule (the planning chat's wording for the CoS; instruction set v1.10.2 becomes v1.11)
One new last rule in agent-files/executive/cos/AGENTS.md:

"- Non-blocking entries (P-56, instruction set v1.11): an entry that covers a whole day or more than one day (an all-day entry, a trip, a vacation, an illness, a conference) is non-blocking by default. Write it with block=free in the detail column, with the start at 00:00 of its first day and the end at 00:00 of the day after its last day. An entry that carries block=free never counts as an overlap, in either direction: do not report a conflict between it and any other entry. If the CEO's own words, quoted in the message you received, say that the entry is blocking or busy, do not write block=free. A timed entry is blocking by default. When a new timed entry overlaps an existing entry and looks like something that can be done alongside other things (reading, watching or listening, a reminder, an errand), do not decide: write the conflict line as the overlaps rule says, and add one sentence to your answer asking whether to make it non-blocking. Write it again with block=free only when the CEO's own words, quoted in the message you received, say yes. Never put block=free on a line that carries privacy=high. Deletes, moves and the journal rules are unchanged."

What the CEO says: nothing special for a trip or a whole day; the default is non-blocking. To make a whole-day entry block, say "blocking" or "busy". To make a timed entry non-blocking, answer yes when asked, or say "non-blocking" in the request.

The COO and the other chiefs do not change: the CEO's words travel in the request as today, and the CoS reads them.

## Part B. The push job (code; the chat writes the design, Claude Code writes the code and tests)
- An entry with block=free in its detail is pushed with transparency transparent (shown as free in Google). Entries without it stay opaque, as today.
- A block=free entry that starts and ends at 00:00 is pushed as an all-day event (Google date fields, the end day exclusive). A block=free entry with times is pushed as a timed free event. Only block=free entries may span more than one day; every other entry keeps the one-day limit.
- The title rule is kept: the date in the name is the date of the first day.
- Deletes still need the CEO's approval first, moves work as today, and the job still never edits a journal line.
- This widens APR-0032 (only title, start and end go to Google) by one field, the free or busy flag. The approval of this draft says so.

## Part C. How it will be tested (handover 44 after approval)
1. Repo: the new rule in the CoS file and the version marker, the push job change, unit tests (an all-day free entry builds an all-day free body; a timed free entry builds a timed free body; a normal entry is unchanged and still limited to one day; a multi-day entry without block=free is refused; the delete gate is unchanged), the health check line for the CoS version.
2. Scratch gateway, synthetic only (names test-): a multi-day block, then a timed entry inside it (no conflict); two overlapping timed entries (conflict as today); a whole-day request with the word "blocking" (no free flag); a passive timed event that overlaps (the CoS asks, writes nothing as written until the CEO says yes); the same through the COO.
3. Live on the TEST calendar only, one gateway restart, the same checks, then read back that Google shows the block as free. Rollback by git revert in the CoS workspace and the previous push job.
4. Then the CEO asks for the Dec 14 to 18 trip block and it is scored in the request log.

## Choices for the CEO
- Whole-day or multi-day entries are non-blocking by default (your mandate), with "blocking" as the spoken override. Say if the override word should be different.
- The CoS asks about a timed event only when it overlaps something and looks passive, so it does not ask on every entry. Say if you want it to ask more often or never.
- A timed entry made non-blocking by your yes stays that way for that entry only.
- Not included: health or finance entries marked privacy=high never become non-blocking.

## What I need from you
"approved as written" or your changes. It becomes the next APR; handover 44 follows. To have it live before Monday Dec 14, approve it by about Dec 8.
