# P-56: calendar entries are non-blocking by default; the CEO says "blocking" when one must block (APPROVED by the CEO, APR-0146)

Decision words (2026-12-06 02:09): "approved but i want all events to be non blocking now, and an event that i want to be blocking i should say it explicitly". This replaces the draft of deploy/loop8/p56-nonblocking-draft.md, where only whole-day entries were non-blocking. The TEST calendar only; the real calendar stays unauthorized.

## What changes for the CEO
- Every calendar entry is non-blocking: it never causes a conflict and never blocks another entry. Two things at the same time are simply both there.
- To make an entry block its time, say "blocking" or "busy" in the request ("book dentist Monday 10 am, blocking"). Then any entry added later that overlaps it gets a conflict and the nearest free slot, as today.
- Whole-day and multi-day entries (a trip, a vacation) are allowed and non-blocking like the rest.
- The question "can this be done alongside other things" of the draft is dropped, because everything is non-blocking by default. Say if you want the reverse question (the CoS asks "should this block?" for things like a flight or a doctor visit).

## Part A. Wording for the CoS (instruction set v1.10.2 becomes v1.11)
A1. In the existing Overlaps rule (S-08, APR-0092), replace the words "check the journal for an entry that overlaps it in time on the same day" by "check the journal for an entry that carries block=busy in its detail column and overlaps it in time on the same day". The rest of that rule stays. Meaning: only a blocking entry causes a conflict; other entries never do.
A2. One new last rule:
"- Non-blocking by default (P-56, instruction set v1.11): every entry is non-blocking unless the CEO's own words, quoted in the message you received, say that the entry is blocking or busy. Write block=busy in the detail column of such an entry (together with privacy=high when both apply, separated by a semicolon); write nothing for every other entry. An entry that carries no block=busy never counts as an overlap, in either direction, and entries written before this rule are non-blocking. An entry may cover a whole day or more than one day (a trip, a vacation): write the start at 00:00 of its first day and the end at 00:00 of the day after its last day; the name carries the date of the first day. To change an entry between blocking and non-blocking, do it as a move: the old line again with status moved, then the new line with status written, same times, with or without block=busy. Deletes, the journal rules and the privacy mark are unchanged. Do not ask whether an entry should be non-blocking."

The COO and the chiefs do not change: the CEO's words travel in the request as today and the CoS reads them.

## Part B. The push job (code)
- Every pushed entry goes to Google with transparency transparent (shown as free) unless its detail carries block=busy, which is pushed opaque (busy) as today.
- An entry whose start and end are both 00:00 and span one day or more is pushed as an all-day event (Google date fields, the end day exclusive). Every other entry keeps the one-day, timed limit.
- A move between blocking and non-blocking updates the existing Google event's flag as well as its times.
- Privacy entries: the display rules stay; the free or busy flag follows block=busy like any other entry.
- Existing events already in Google stay as they are (busy) until the CEO decides; the CoS check treats them as non-blocking from v1.11. A one-time update of existing events to free is a separate choice (see below).
- This widens APR-0032 (only title, start and end go to Google) by the free or busy flag and by all-day dates. Deletes still need the CEO's approval first, and the job never edits a journal line.

## Choices still open (not part of this approval)
1. Existing events in Google (today all busy): leave them, or run one update that sets them all to free. Recommended: update them, so what Google shows matches the new rule; it touches only the free or busy flag of mandated entries on the TEST calendar. Say "update existing" or "leave existing" and it becomes its own small step.
2. The reverse question for flights and visits (above).
3. Health and finance entries (privacy=high) are non-blocking like the rest under "all events"; the earlier idea of excluding them is dropped. Say if you want them to stay blocking.

## How it is installed and tested
Handover 44 (deploy/after-loop7/handover-44-claude-code-vm.md): repo changes and tests, a scratch run with synthetic entries, then the TEST calendar live with one gateway restart. After it is live the CEO re-sends "book my next workout Wednesday 7 am" and asks for the Punta Cana block, and both are scored in the request log.
