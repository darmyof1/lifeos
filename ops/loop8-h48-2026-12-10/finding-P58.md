# Finding: the cause of P-58 (the false failure after a purchase hand-off)

Status: **cause proven for what triggers it; the fix wording works in most runs but not in every run.** All runs are scratch (own state, own port, no Slack, synthetic items named test-), explicit-session CLI route, new session IDs (loop48-...).

## What happens (from the raw run, synthetic)
1. The COO forwards a purchase to the CFO with sessions_send and waits for the result (it passes a 240 second timeout and waits).
2. The CFO writes its budget line first (the line is always written; no data is lost).
3. Then the CFO answers the COO with its OWN sessions_send to the COO session ("Handled and logged ..."), as well as the normal reply that the platform returns to the waiting COO call.
4. The COO session is still inside that waiting call, so the send is refused: SESSION_WORK_START_CHANGED ("changed while starting work. Retry.").
5. The CFO then retries or sends a FAILURE message to the COO (its own rule: failures go to the COO). That send is refused the same way. Result in the send log: two cfo -> coo errors per hand-off, and the COO's answer to the CEO mentions a failure although the line landed.
So: the error is not about the data. It is the CFO sending to a session that is waiting for the CFO's reply.

## The test (one sentence differs; the CFO own-channel post rule is removed in these scratch runs only, because scratch has no Slack and that rule would send a real FAILURE message of its own)
| CFO sentence | hand-offs | hand-offs with a cfo -> coo error |
|---|---|---|
| old: "Reply to the COO in one sentence." (control) | 5 | 5 |
| candidate (approved): "Answer in your normal reply; do not use sessions_send to answer the COO." | 16 | 2 |
| alternative 1: "Your reply to the PURCHASE message is your normal reply; never use sessions_send to the COO to confirm, answer or report on it." | 9 | 0 |
| alternative 2: "Do not send the COO any message about a PURCHASE message (no confirmation and no retry), because the COO is waiting for your normal reply and a send to it fails." | 4 | 0 |
The 2 candidate failures came together in one scratch session (the chain where the CEO tells the COO and the COO asks the CLO and the CFO in parallel). In 7 other runs of that same chain the candidate was clean.
Raw: trial-v4.txt, trial2-v4.txt, trial2-v2.txt, trial3-all.txt, trial4-all.txt, scenarios-scratch/*.

## What was installed live
The approved candidate, as written (it is clearly better than the old sentence: 14 of 16 clean against 0 of 5). It is not perfect. The first alternative had no failure in 9 hand-offs; that is a possible class 1 follow-up (one sentence), not installed because only the approved wording may go live.

## Something else seen (scratch only)
Scratch has no Slack. With the own-channel post rule in place the CFO (and CLO) then send a FAILURE message to the COO about the missing Slack post, and that send also errors. This does not happen live (Slack is up). If a live own-channel post ever fails while the COO is waiting, the same error can come back.
