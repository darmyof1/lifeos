# P-62: the COO's send call names its fields (APPROVED, APR-0157)

Status: approved by the CEO on 2026-12-25 01:19 ("go with 1 and 3 as recommend"). Class 2; the wording is scratch-tested in handover 53 before anything goes live; if the tested wording must change, the CEO is asked once more.

## Why
Batch 1b (ops/measurement-batch-1b.md, rows 60 to 67 of ops/real-request-log.md): the COO's two PURCHASE sends for test-cushion9 used mode notify and came back queued; the CFO never ran (no planned and no paid line). 24 other PURCHASE sends had no mode and completed. The COO file never names the send fields; the CHO's calendar hand-off (APR-0075) does and forbids notify. In 30 days: 44 COO sends, 38 completed with no mode, 2 queued with no mode, 2 queued with notify, 1 error, 1 with no result.

## The change (COO file only, COO v1.10.16 to v1.10.17)
A new rule after the Purchases rule:
"- Send call (P-62, instruction set v1.10.17): every sessions_send you make to another agent uses exactly these fields: sessionKey agent:<id>:main (the id is cfo, clo, cho or cos), message (the whole task in plain words), mode followup, timeoutSeconds 240. Never set watch. Never use mode notify or resume. Do not look up the tool's API files or list sessions first. The returned reply is the result. If a call fails or returns queued, resend the same message once with the same fields."
Nothing else changes.

## Test and install gate (handover 53)
Scratch: 14 runs across the purchase chain, the CHO route, a direct CEO purchase, a status question and a calendar add; 0 sends with mode notify or queued, all CFO lines land, no older line edited, at most 1 cfo to coo error; plus a 6-run baseline on the old wording. Then live: three new plan-paid-spent triples (test-cushion10 and two more). One gateway restart in the allowed window.

## Final wording, live since 2026-12-25 03:40 AST (APR-0160)
The last sentence of the wording above was replaced after scratch round 1 gave two paid lines for 2 of 8 purchases told to the COO directly. The live rule is:
"- Send call (P-62, instruction set v1.10.17): every sessions_send you make to another agent uses exactly these fields: sessionKey agent:<id>:main (the id is cfo, clo, cho or cos), message (the whole task in plain words), mode followup, timeoutSeconds 240. Never set watch. Never use mode notify or resume. Do not look up the tool's API files or list sessions first. The returned reply is the result. Resend the same message once, with the same fields, only if the call failed or returned queued and no reply came; never resend after a reply. Send the CFO each purchase once per item and status: if you already sent it in this conversation, do not send it again, even when a chief sends you the same PURCHASE or the event ID differs, and tell that chief the CFO already has it. When you route a purchase that the CEO told you to a chief to record, end your message with: The CFO has been told; do not send PURCHASE."
Known limit: a real second purchase of the same item with the same status in one conversation may not reach the CFO. Until the bus is live the CEO gives a repeat purchase a different name. Untested: the resend after a queued result.
