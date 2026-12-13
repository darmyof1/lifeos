# Handover 50 follow-up: gap 1 diagnosis (2026-12-12, read-only plus scratch)

Source: Claude Code's report REPORT-50-gap1.md, as pasted by the CEO on 2026-12-12 23:46 (counts and test- names only). No live change, restart or live agent run was made for it.

## Part 1: the two live runs (test-pillow3, test-vase4)
- The COO's paid message to the CFO said paid: yes. It carried the planned event ID: yes. It carried the paid event ID: no.
- The CFO session recorded a reply: yes. Words in the CFO's own text: "already" 2 (pillow3) and 1 (vase4); "duplicate" 0; "fail" 0.
- On the paid message the CFO made one tool call (a read of the budget file) and wrote nothing. The CLO's own paid send held both IDs; the COO forwarded only the planned one.
- Likely cause (an inference from the rule wording): the CLO and CHO rules send the paid PURCHASE "with the event ID of the planned line"; the CFO rule ADR-0018 says "If an event ID was already handled, do not write again"; the CFO Purchases rule says to append a paid line that names the planned event ID. The rules conflict when the only ID received is the planned one. The wording is older than P-60.

## Part 2: scratch, 8 plan-then-paid pairs per arm (synthetic, no Slack, own-channel rules kept)
| Measure | Current files (P-60) | Previous files (CFO v1.17) |
|---|---|---|
| Planned CFO lines landed | 8 of 8 | 8 of 8 |
| Paid CFO lines landed | 8 of 8 | 5 of 8 |
| cfo to coo send errors (SESSION_WORK_START_CHANGED) | 16 | 13 |
- P-60 did not cause gap 1: the previous files also miss paid lines. P-60 is not shown to fix it: in the current-files arm the COO forwarded both IDs in 8 of 8, but live it forwarded only the planned one in 2 of 2, so scratch did not reproduce the live condition.
- Limits: the forwarded IDs of the previous-files arm were not checked (the counter could not read that arm's line format and the scratch folder was gone); the send errors are probably the own-channel Slack post failing in scratch (not verified); small samples.
- Claude Code's suggestion: the paid message always carries both IDs. The planning chat chose a CFO-side sentence instead (P-61, APR-0156): it works whatever the COO forwards.
