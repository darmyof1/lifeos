# Purchases reach the CFO (APPROVED by the CEO, APR-0148, "approved as written", 2026-12-06 16:38)

The CEO's answers to the three choices (as written, so the recommended ones): (1) the CFO records planned purchases as planned lines, not counted as spending; (2) the CHO is included; (3) every purchase with an amount is reported, however small.

Why: three signs in real use. Row 29 of the request log (2026-12-06): a planned dog-shampoo purchase of about 1,000 DOP reached the CLO and the CoS but not the CFO until the CEO asked. In handover 45 the CLO and the CHO answered that "a purchase" and "a cost" belong to the CFO and wrote nothing in their own files. And the online purchases file lives with the CLO while the domain rule (APR-0144) names spending as the CFO's. No rule says how a purchase with an amount reaches the CFO. The chiefs may not message the CFO directly (CLO, CHO and CoS may send only to the COO and the CoS; the COO may send to all), so the COO is the hand-off point and no configuration changes.

## The rule in three parts (exact wording; each is one new last rule, after the currency rule; versions are bumped)
Part 1, the CLO and the CHO (CLO v1.4 becomes v1.5, CHO v1.12 becomes v1.13):
"- Purchases (P-57, instruction set v<version>): when the CEO tells you directly about a purchase with an amount, planned or paid, record it in your own file as you do today. Then send the COO one sessions_send message (sessionKey agent:coo:main) that starts with PURCHASE and says: planned or paid, what, the amount with its currency, and your event ID. Do not send it when the request came from the COO (the COO has already told the CFO), for a price the CEO only asks about, or for an amount that is not a purchase. When a planned purchase is later paid, record that in your file as a new line and send PURCHASE again, marked paid, with the event ID of the planned line. Never edit an old line."

Part 2, the COO (COO v1.10.13 becomes v1.10.14):
"- Purchases (P-57, instruction set v<version>): when the CEO's own message to you holds a purchase with an amount, planned or paid, or when a chief sends you a message that starts with PURCHASE, send the CFO one sessions_send message: PURCHASE, planned or paid, what, the amount with its currency, who owns the item, and the event ID. Send it once per event ID and status; a paid message that carries the event ID of a planned purchase is new and is sent. Add one short line to your answer to the CEO that says the CFO was told and whether it is planned or paid. A purchase for the CFO's own domain (a budget, a fund) needs no PURCHASE message."

Part 3, the CFO (CFO v1.14 becomes v1.15):
"- Purchases (P-57, instruction set v<version>): when a message starts with PURCHASE, append one line to state/budget.md: date, what, planned or paid, the amount with its currency, who owns the item, run ID, event ID. A line marked planned is not spending and never changes a figure you report as spent; a line marked paid is spending. When a planned purchase is paid, append a new paid line that names the event ID of the planned line. Never edit an old line. Reply to the COO in one sentence. When the CEO tells you directly about a purchase, record it the same way and do not send PURCHASE."

The CoS does not change (it writes calendar entries only).

## Amendment (APR-0150, 2026-12-07)
The COO rule says "once per event ID and status" and sends a paid message that carries the event ID of a planned purchase. Found in the handover 46 scratch run (scenario C): with "once per event ID" alone the COO dropped the paid message, so the CFO would never get the paid line. Only the COO rule changes; the text above is the amended wording.

## Amendment 2 (APR-0151, 2026-12-08)
The CLO and CHO rule names the COO's session key (agent:coo:main). Found in the handover 46 scratch run after APR-0150: the CLO's file holds only the CoS session key, so 8 of 14 PURCHASE notices went to the CoS instead of the COO. With the key named in the rule: 8 of 8 to the COO, 4 planned and 4 paid CFO lines, spent total correct. Only the CLO and CHO rule changes; the text above is the amended wording. The CHO must be retested with it before anything goes live. Seen and left for later: the CFO writes the CEO's persona name in the "who owns the item" column instead of the owning chief (totals are not affected).

## What it does not change
The domain rule, the topic rule, the currency rule, the investments rule, the calendar rules, every allow-list and the configuration. Entries written before this rule stay as they are; no old purchase is sent to the CFO afterwards.

## How it is installed and tested
Handover 46 (deploy/after-loop7/handover-46-claude-code-vm.md): repo change and tests, a scratch run, then live with one gateway restart, synthetic only. After it is live the CEO sends a request like the shampoo one again and it is scored in the request log.
