# P-49 test plan: eight cross-agent requests (APPROVED by the CEO, APR-0145, "option A is approved")

Purpose: the review of 2026-12-01 (research/p49-review-2026-12-01.md) found that the real-request log barely tests work that crosses agents, which is where Fable's single-agent argument bites. This plan fills that gap with real use. Nothing is built or installed; the CEO types real requests in Slack and the planning chat scores them in ops/real-request-log.md (rows 22 onward).

## The eight requests (the CEO picks the content; these are the kinds)
All go to the COO's channel as top-level messages with an @mention of the COO, because the COO routing is what is being tested.
1. Compound x4: log something and book a calendar entry in one message (for example, log an episode for the CLO and book the next one; log a dental follow-up and book the check-up; log a dog grooming and book the next; log a workout and book the next). The CoS writes only to the TEST calendar.
2. Status x2: ask the COO what you last told a chief about an item you typed directly in that chief's own channel (one for the CLO, one for the CHO or CFO). Say "last thing I told" or "last question I asked" as you mean it.
3. Two-domain x2: one message that touches two chiefs (for example, a diet change with its grocery budget line, CHO and CFO; a purchase for the dogs, CFO and CLO).

## How a request is scored (same scale as the log: pass, partial, fail)
- pass: the right chiefs got it and the right state exists afterwards (file lines, the TEST calendar entry), with no action from the CEO beyond the request.
- A boundary failure is a fail or partial caused by the split between agents: wrong agent, nothing written, one half of a compound request lost, a hand-off that never arrived, a status answer from the wrong session, a late or missing report back to the CEO. Anything else (a typo, a wrong value inside one chief) is recorded but is NOT a boundary failure.
- "checked" means a read-only look at the file counts or the TEST calendar; "reported" means the agents said it. The CEO glances at the TEST calendar after each compound request; counts-only checks of files can be asked of Claude Code.

## The trigger (decided in advance)
- 3 or more boundary failures in the eight: draft Option B (a single-agent prototype in a scratch gateway, replaying these request types) for the CEO to approve.
- 0 or 1 boundary failure: draft the closing of P-49 as "keep five agents" (an APR) for the CEO to approve.
- Exactly 2: the planning chat shows the failures and the CEO decides.
Fewer than eight requests in a week is fine; the plan simply stays open until eight are scored. The CEO may add other requests at any time; they are scored too but do not count toward the eight.

## What does not change
The five-agent design, all instruction files, the domain rule (APR-0144), the topic rule (APR-0142), the real calendar (still not authorized), and the repo staying public (APR-0114).
