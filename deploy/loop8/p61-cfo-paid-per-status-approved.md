# P-61: the CFO counts "already handled" per event ID and status (APPROVED, APR-0156)

Status: approved by the CEO on 2026-12-12 23:47 (yes). Class 2; the wording is scratch-tested in handover 51 before anything goes live; if the tested wording must change, the CEO is asked once more.

## Why
Handover 50 live: after a planned purchase, "I paid X" for the same item made the CLO write its paid line and the COO send PURCHASE to the CFO, but the CFO wrote no paid line (2 of 2). The COO forwarded only the planned event ID (the CLO and CHO rules send the paid message with the event ID of the planned line). The CFO's ADR-0018 line ("If an event ID was already handled, do not write again") made it skip the paid message. Scratch on the previous files also missed 3 of 8 paid lines. See ops/handover-2026-12-12-claude-code-report-50-gap1.md.

## The change (CFO file only, Purchases rule, CFO v1.18 to v1.19)
Added after the sentence "When a planned purchase is paid, append a new paid line that names the event ID of the planned line.":
"The rule that an event ID already handled is not written again counts per event ID and status. A PURCHASE marked paid is new even when its event ID is the one of a planned line you already wrote: append the paid line. Skip a PURCHASE only when a line with the same event ID and the same status already exists, and then reply with the earlier result."
Nothing else changes. The ADR-0018 line stays.

## Test and install gate (handover 51)
Scratch, forced live condition (a paid message with only the planned event ID), 8 runs on v1.18 and 8 on v1.19; a retry check (same paid message twice writes one line); the normal chain; an order edge. Install only if 8 of 8 paid lines land on v1.19, the retry check writes one line, no older line is edited and the error count stays within the limit of the handover. One gateway restart in the allowed time window.
