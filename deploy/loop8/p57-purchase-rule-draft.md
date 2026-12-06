# P-57 draft: who records a purchase with an amount (DRAFT, waits for the CEO)

Why: three signs in real use. Row 29 of the request log (2026-12-06): a planned dog-shampoo purchase of about 1,000 DOP reached the CLO and the CoS but not the CFO until the CEO asked. In handover 45 the CLO and the CHO answered that "a purchase" and "a cost" belong to the CFO and wrote nothing in their own files. And the online purchases file lives with the CLO while the domain rule (APR-0144) names spending as the CFO's. No rule says how a purchase with an amount reaches the CFO. The chiefs may not message the CFO directly (CLO, CHO and CoS may send only to the COO and the CoS; the COO may send to all), so the COO is the hand-off point and no configuration changes.

## The rule in three parts (wording; each is one new last rule; versions are bumped)
Part 1, the CLO and the CHO (CLO v1.4 becomes v1.5, CHO v1.12 becomes v1.13):
"- Purchases (P-57, instruction set v<version>): when the CEO tells you directly about a purchase with an amount, planned or paid, record it in your own file as you do today. Then send the COO one sessions_send message that starts with PURCHASE and says: planned or paid, what, the amount with its currency, and your event ID. Do not send it when the request came from the COO (the COO has already told the CFO), for a price the CEO only asks about, or for an amount that is not a purchase. When a planned purchase is later paid, record that in your file as a new line and send PURCHASE again, marked paid, with the event ID of the planned line. Never edit an old line."

Part 2, the COO (COO v1.10.13 becomes v1.10.14):
"- Purchases (P-57, instruction set v<version>): when the CEO's own message to you holds a purchase with an amount, planned or paid, or when a chief sends you a message that starts with PURCHASE, send the CFO one sessions_send message: PURCHASE, planned or paid, what, the amount with its currency, who owns the item, and the event ID. Send it once per event ID. Add one short line to your answer to the CEO that says the CFO was told and whether it is planned or paid. A purchase for the CFO's own domain (a budget, a fund) needs no PURCHASE message."

Part 3, the CFO (CFO v1.14 becomes v1.15):
"- Purchases (P-57, instruction set v<version>): when a message starts with PURCHASE, append one line to state/budget.md: date, what, planned or paid, the amount with its currency, who owns the item, run ID, event ID. A line marked planned is not spending and never changes a figure you report as spent; a line marked paid is spending. When a planned purchase is paid, append a new paid line that names the event ID of the planned line. Never edit an old line. Reply to the COO in one sentence. When the CEO tells you directly about a purchase, record it the same way and do not send PURCHASE."

The CoS does not change (it writes calendar entries only).

## What it does not change
The domain rule, the topic rule, the currency rule, the investments rule, the calendar rules, every allow-list and the configuration. Entries written before this rule stay as they are; no old purchase is sent to the CFO afterwards.

## Choices for the CEO
1. Planned purchases: the CFO records a planned line, not counted as spending, so a plan like the shampoo is visible before it is paid (recommended). Or the CFO records only paid purchases.
2. The CHO is included (supplements, class fees). Say if you want it left out.
3. Every purchase with an amount is reported, however small. Say if you want a minimum.

## How it will be tested (handover 46 after approval)
Repo change and tests, a scratch run, then live with one gateway restart, synthetic only (names test-, never the real budget file for anything but the CFO's own test lines):
- the CEO tells the CLO directly about a planned purchase: the CLO writes its line, the COO is sent PURCHASE, the CFO gets one planned line, and the COO's answer or the CLO's channel shows it;
- the same through the COO: the CFO gets exactly one line (no duplicate from the CLO);
- paid after planned: one new paid line naming the planned event ID; "how much did I spend" counts only paid lines;
- a price the CEO only asks about: nothing recorded; an amount in the CFO's own domain: no PURCHASE message; the CHO case;
- no old line changed; line counts before and after.
After it is live the CEO sends the shampoo type of request again and it is scored in the request log.

## What I need from you
"approved as written" with your answers to the three choices, or your changes. It becomes the next APR and handover 46 follows.
