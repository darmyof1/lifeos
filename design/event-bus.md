# General event bus: design

Status: approved for a SCRATCH build only (APR-0158, 2026-12-25). Nothing here is live. Going live needs a separate approval per event type.

## 1. In one paragraph
Agents stop passing records to each other in chat messages. An agent understands the CEO's request and calls one tool, `bus_publish`, with a small structured event. Code checks the event, stores it once, does the write or wakes the right agent, and reports whether it landed. Every agent can read the whole bus. The COO stays the CEO's front door; code does the delivery.

## 2. The parts
| Part | What it is | Does a model decide anything here? |
|---|---|---|
| Bus store | One append-only event table (SQLite) on the VM | No |
| `bus_publish` | Tool: send an event | The agent fills in the fields; code validates them |
| `bus_read` | Tool: search events by agent, date, item, status | No |
| `bus_finish` | Tool: a woken agent closes its event with a result | The agent writes the result; code checks it |
| Writers | Code that appends the line to the right state file | No |
| Dispatcher | Code that wakes an agent, retries, and marks failures | No |

There is one bus and one inbox per agent. An inbox is only a filter on the "to" field, so a new agent is one more name in a list. Executive and department are permission groups, not separate buses.

## 3. What an event holds
Event ID (made by code), request ID (all events from one CEO message share it), time, from (set by code, so an agent cannot pose as another), to, type, the fields for that type, status, test flag, and the event it follows (a payment names its plan).

Status: accepted, delivered, done, or failed with a reason. An event in "accepted" or "delivered" past its time limit becomes failed and is shown to the CEO once. Nothing disappears silently.

## 4. Event types in version 1
| Type | Example | What code does |
|---|---|---|
| record.logged | "45 minutes of yoga" | Appends the line to the owner's file |
| purchase.recorded | "paid 470 for X" | Appends the owner's line AND the CFO's line together, or neither |
| budget.set | "groceries 130 a week" | Appends a new budget line; never edits the old one |
| calendar.requested | "dentist Tuesday 10:00" | Checks overlaps, appends the journal line; the existing push job does the rest. A real conflict wakes the CoS to propose times |
| question.asked | "CFO, can we afford this?" | Wakes the agent in its own session for that event and returns the answer |

Two-part requests ("log X and book Y") are two events under one request ID. The COO's answer lists both results. Direct writes finish inside the same tool call, so the CLO can truthfully say that the CFO has it.

## 5. Privacy: what changes and what stays
Changed on the bus, between the CEO's own agents: any agent may read any event; any agent may publish to any inbox within section 6; chiefs no longer pass a privacy mark by hand (code sets it on calendar entries, so the calendar display works as today).

Raw files stay in their own folders. Agents share through the bus, so one agent cannot damage another's files and no agent carries every file in its context.

Kept:
- Real data never goes into the public repo, tests or handover packages.
- No passwords, card numbers or account numbers on the bus. Code rejects card-like and token-like values.
- Deletes still need the CEO's approval. The real calendar stays off until the CEO decides.
- An agent that is later given web access does not get open reading of the bus: a web page can carry hidden instructions, and an agent that can read everything and reach the internet could leak it.
- High-privacy data on the cloud model: accepted for now (APR-0159).

## 6. Who may write what
| Record | Who may request it |
|---|---|
| Health records | CHO, or the COO for the CEO |
| Lifestyle records | CLO, or the COO for the CEO |
| Budget and investments | CFO, or the COO for the CEO; purchases from any chief |
| Calendar add or move | Any agent |
| Calendar delete | Unchanged: CEO approval |

## 7. What becomes simpler
Removed from the agents' instruction files once live: the PURCHASE rules, "once per event ID and status", send modes and timeouts, resend rules, FAILURE messages, answer-once and acknowledgement rules, and the rule for hiding test items (code hides them unless asked by name).

## 8. What the bus does not fix
- An agent that misunderstands the CEO, or answers without calling the tool. The test counts this separately.
- A bus that stops. The health check must watch it, and an agent must say "not recorded" when the tool fails.
- Backups: the bus store must be added to the weekly backup and to a restore test before it goes live.

## 9. Build, test and rollout
Scratch build, tests and pass marks: deploy/after-loop7/handover-54-claude-code-vm.md. If they fail, the single-agent option goes back to the CEO.

Live, one type at a time, each with a backup, a rollback and the CEO's yes: purchases, records and budget, calendar, questions. When a type moves, its old messaging rule is removed in the same change, so two paths never run together. New agents (the CSTO, the CKO, more chiefs) come only after that.
