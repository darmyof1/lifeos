# Currency rule for all five agents (APPROVED by the CEO, APR-0147, "A approved as written")

Why: on 2026-12-06 the CEO told the CLO and the CFO in a Slack thread that "amounts without a currency are DOP". Both said they had written it to no file (it lived only in that thread's session), so a reset, a compaction or a new thread loses it. The currency is not personal data, so it goes into the instruction files, which every session reads.

## The rule (one new last rule in each of the COO, CoS, CHO, CFO and CLO instruction files; exactly this wording)
"- Currency (instruction set v<version>): an amount with no currency is DOP. When you write an amount without a currency, write DOP next to it."

## Versions
COO v1.10.12 becomes v1.10.13; CHO v1.11 becomes v1.12; CFO v1.13 becomes v1.14; CLO v1.3 becomes v1.4; CoS v1.11 becomes v1.11.1 (handover 44 must be installed first; if the CoS is still on v1.10.2 the script does the other four and reports the CoS as not done). Nothing else in any file changes.

## What it does not do
It does not change an old line: entries written before this rule and stored without a currency (for example an earlier vehicle purchase) stay as they are. The CEO can tell the CLO and CFO once which currency such an entry had, and they add a new line. An amount that states a currency (for example 100 USD) keeps it. The standing-preferences rule (a file the agents write the CEO's standing words to) is a separate, later option and is not part of this approval.

## How it is installed and tested
Handover 45 (deploy/after-loop7/handover-45-claude-code-vm.md): repo change and tests, a scratch run, then live with one gateway restart, using fresh sessions so the rule is proven to hold without the old thread.
