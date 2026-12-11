# Fix the known defects before the next measurement (APPROVED by the CEO, APR-0153, 2026-12-10 23:18)

The CEO's answers to the five choices: (1) a neutral USER.md replaces the invented persona in all five agents; (2) old test lines stay as they are and the test-items rule is added; (3) the purchase landing check in the health check: yes; (4) the three change classes: yes; (5) the scratch experiment as handover 49: yes.

Why: three outside reviews (2026-12-10) and our own records agree that the known defects must be gone before the next 20 real requests are scored. One approval, one handover (handover 48): deploy/after-loop7/handover-48-claude-code-vm.md. Handover 49 (the scratch experiment) is written after 48 is live.

Versions: COO v1.10.14 to v1.10.15, CoS v1.11.1 to v1.11.2, CHO v1.13 to v1.14, CFO v1.15 to v1.16, CLO v1.5 to v1.6. "v<version>" below is written by the install script as the file's new version (never "vv").

## Part A. The real-data rule (replaces the stale "synthetic" lines)
Remove these lines: in the COO, CoS, CHO and CFO files "- All data in Loop 1 is synthetic. Do not ask the CEO for personal information. (APR-0052)"; in the CLO file "- All data in Loop 7 is synthetic. Do not ask the CEO for personal information. (APR-0052)"; in the CFO file also "- All amounts in Loop 7 are synthetic. If a message looks like real account data, stop and tell the CEO to keep it out of the chat. (APR-0052)". In the place of the first line of each file put this one rule:
"- Real data (instruction set v<version>): the CEO's information is real. Keep it inside the CEO's own Slack channels and your own workspace; never copy it into a repo or a test, and send it only where your allow-list lets you. Ask only for what the request needs. Never ask for a password, card number or account number; if a message holds one, tell the CEO to leave it out."

## Part A2. USER.md (all five agents)
Replace the whole file with exactly:
"# USER.md - the CEO
- No name is stored here. Real details are added by the CEO on the VM only (P-55); nothing real is ever committed to the repo.
- Time zone: AST (UTC-4) (APR-0015)
- Currency: DOP (APR-0147)"

## Part B. P-58 (the false failure)
In the CFO purchase rule replace the sentence "Reply to the COO in one sentence." with "Answer in your normal reply; do not use sessions_send to answer the COO." This is a candidate. Claude Code first finds the cause in scratch (the CFO's own send back to the COO fails with SESSION_WORK_START_CHANGED although the line is written). If this wording works, it goes live as written. If scratch shows it does not, Claude Code returns the wording that did work, installs nothing of Part B live, and the planning chat asks the CEO once more.

## Part C. The owner column
In the COO purchase rule replace "who owns the item" with "which chief owns the item (CLO or CHO), never a person's name". In the CFO purchase rule replace "who owns the item" with "the chief that owns the item (CLO or CHO), never a person's name".

## Part D. Test items (one new last rule in the COO, CHO, CFO and CLO files)
"- Test items (instruction set v<version>): an item whose name starts with test- is a test. Leave it out of every total, list and answer unless the CEO asks for test items by name. Never edit or delete it."
Old test lines in the real files are not touched.

## Part E. The purchase landing check (health check; repo and live health-check.py)
Counts only: for the last 7 days, the number of PURCHASE messages the COO sent to the CFO (send log) and the number of lines with a PURCHASE event ID in the CFO's state/budget.md; a PASS line shows both numbers; WARN when a sent message has no line. Nothing from a line is printed.

## Part F. The three change classes (adopted, used from the next change)
Class 1: a typo or clarification inside an already approved rule: one line in a change log, one check, no new approval.
Class 2: a behaviour change (a rule, a topic, a routing): the CEO approves the behaviour once; one numbered package covers a coherent group of related changes; the wording is scratch-tested before the CEO is asked to approve it; one live run; one short report.
Class 3: security, privacy, identity, money, deletes, the real calendar, state migration: explicit approval of the exact change, scratch with negative tests, backup and rollback, live test with controlled data, evidence review.
Written in ops/change-classes.md.

## What it does not change
The domain, topic, currency, purchase and non-blocking rules (apart from Parts B and C), every allow-list and the configuration. No old state line is changed. The CEO's rule stands: no new topics until the next 20 real requests are scored.
