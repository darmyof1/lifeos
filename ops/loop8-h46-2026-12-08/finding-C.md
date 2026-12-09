# Handover 46, scratch scenario C fails: a paid purchase after a planned one does not reach the CFO

Status: live not changed. Synthetic data only.

## What happened (scratch, rerun 2026-12-07 20:44 to 20:46)
- A: the CLO's planned PURCHASE reached the COO and then the CFO (one planned line).
- C: the CLO wrote its new paid line and sent PURCHASE paid to the COO with the planned event ID, as its rule says.
- The COO did not send it on. Its own words in the scratch session: "duplicate paid-purchase report for event `loop46-s2-a-clo-01`; no new CFO notice was sent because this event ID was already forwarded."
- The CFO has no paid line, so D answers 0 DOP spent instead of 310.
- First scratch run, C: also no paid line at the CFO; the send log showed a CLO send to the CoS and none to the COO (cause not examined).

## Cause (in the approved wording)
- CLO and CHO rule: "send PURCHASE again, marked paid, with the event ID of the planned line."
- COO rule: "Send it once per event ID."
The two together make the paid message look like a repeat.

## A possible fix (a proposal only; needs a new approval; not applied)
In the COO rule replace "Send it once per event ID." with:
"Send it once per event ID and status; a paid message that carries the event ID of a planned purchase is new and is sent."

## Second finding, after APR-0150 (2026-12-07 21:28 to 21:52, scratch)
- Purchase notices from the CLO with the approved wording: 8 of 14 went to the CoS (sessionKey agent:cos:main), not the COO, while the CLO reported the COO as told. The only exact session key in the CLO file is the CoS one (calendar rule); the purchase rule gives none. Planned notices in the last four repeats: 4 of 4 to the CoS.
- When a paid notice did reach the COO in those repeats, the CFO got a paid line. The "same event ID after a planned line" case of APR-0150 was not exercised there, because the planned notice had gone to the CoS.
- Trial of a PROPOSAL, scratch copy only (repo and live unchanged): in the CLO and CHO rule, "send the COO one sessions_send message (sessionKey agent:coo:main) that starts with PURCHASE". Four planned-then-paid CLO pairs: 8 of 8 notices to the COO, 4 planned and 4 paid CFO lines, each paid line names its planned event ID, the CFO answered 1,040 DOP spent (110+210+310+410, correct). The CHO was not re-tried with the proposed words.
- Also seen: the CFO line's "who owns the item" field reads the persona name of the CEO, not the owning chief.
- Raw: runP3-scratch.log, runR-scratch.log, runT-scratch.log.
