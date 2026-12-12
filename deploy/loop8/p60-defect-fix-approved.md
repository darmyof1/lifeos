# P-60: fix what measurement batch 1 found (APPROVED, APR-0155)

Status: approved by the CEO on 2026-12-11 23:11 (APR-0155). Nothing is installed yet (handover 50). Class 2 (ops/change-classes.md): Claude Code scratch-tests the wording first; if a tested wording differs, the planning chat asks once more before anything goes live. "v<version>" is written by the install script (never "vv").

## What batch 1 found (2026-12-11, rows 40 to 59 of ops/real-request-log.md)
1. The test-items rule of APR-0153 (Part D, my wording) was read by the CLO as "do not record test items": for "I plan to buy a test-pillow" and "I paid 470 for the test-pillow" the CLO answered "I leave test- items out of tracking" and wrote nothing (the paid one only after the CEO pointed it out). By design the rule also hides test items from status answers and calendar lookups, so six of the 20 requests could not be scored.
2. The CFO edited an older line in place: for "set the grocery budget at 120 a week" it replaced the standing weekly grocery line (150 USD) with "DOP 120". Cause: the CFO file line 5 says "When the COO forwards a diet or meal plan change, adjust the weekly grocery budget line", which means edit in place and breaks the append-only rule of the state files.
3. A CHO workout-tracker line older than the batch changed at 22:37 (matches the request to log a run). What changed is not yet known (the file is not in git).

## Part A. The test-items rule (COO, CHO, CFO, CLO)
Replace the rule with:
"- Test items (instruction set v<version>): an item whose name starts with test- is a test. Record it like any other item when the CEO tells you about it. Leave it out of every total, list and answer unless the CEO asks for test items by name. Never edit or delete it."

## Part B. The CFO grocery line (CFO file, line 5)
Replace "adjust the weekly grocery budget line and say why in one sentence." with "append a new line for the weekly grocery budget (date, the new amount with its currency, why in one sentence, run ID, event ID) and say why in one sentence. Never edit the old line; the newest grocery line is the current budget."

## Part C. Look first, then repair (counts only until the CEO says)
Claude Code compares the CFO budget file (git) and the CHO workout tracker (the latest backup) with their state before the batch, and reports counts only: how many older lines changed, whether each changed line is a batch line (test-) or an older real line. It repairs nothing by itself.
Choice 1 below decides the repair.

## Part D. Install
One handover (50): scratch test of A and B first (the batch-1 requests 5, 6, 15 and the status and calendar questions by name), then live with one gateway restart; versions COO v1.10.15 to v1.10.16, CHO v1.14 to v1.15, CFO v1.17 to v1.18, CLO v1.6 to v1.7. No config, allow-list or plugin change. The health check append-only line must show 0 lines removed after the install.

## Then measurement batch 1b
The six unscored requests and the two failed ones are asked again, by name (so the test-items rule allows them): #5, #6 (clean repeat), #8 to #11 ("... about the test-pillow"), #15 (the grocery request worded for the test-meals plan only), #18 (on dates where no older busy test event is), #20 (naming the test entries). Same decision rule as batch 1.

## Choices for the CEO
1. The CFO grocery line (and the CHO line, if a real one changed): (a) restore it exactly from the backup or git, with one new line saying so (recommended); (b) leave it as it is now.
2. Parts A and B as written: yes or changes.

## CEO's answers (2026-12-11 23:11)
1. Restore the grocery line exactly from backup (the CHO line too, only if an older real line changed). 2. Parts A and B: yes.
Where Part C says to ask, the planning chat is asked again if the old text cannot be established exactly.
