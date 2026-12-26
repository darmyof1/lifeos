# Approvals ledger

Only entries with `Status: approved` are binding. Quotes are the CEO's own answers from the
decision review (2026-10-10). Open items are in `decisions/PENDING.md`.
Each ADR cites these IDs. A change to an approved decision needs a new entry, not an edit.

## APR-0001 — Triage runs locally
Status: approved
Decided by: CEO
Your words: "triage is local, it has always been"
Applies to: ADR-0004; contracts/models/aliases.yaml (triage)

## APR-0002 — Cloud code model is GPT-6 Luna
Status: approved
Decided by: CEO
Your answer: "change to GPT-6 Luna"
Applies to: contracts/models/aliases.yaml (cloud-code)

## APR-0003 — Genesis model is Opus 5.5
Status: approved
Decided by: CEO
Your answer: "b" (move to claude-opus-5-5)
Applies to: contracts/models/aliases.yaml (genesis-brain, cloud-reasoning-high). Model ID still needs a probe (PENDING P-06).

## APR-0004 — Local model is a smaller model, about 12–14B
Status: approved
Decided by: CEO
Your answer: "a" (smaller local model, about 12–14B)
Applies to: contracts/models/aliases.yaml (local-primary). The exact model is not yet chosen (PENDING P-05).

## APR-0005 — Genesis inputs are a sanitized seed set you approve
Status: approved
Decided by: CEO
Your answer: "b"
Applies to: bootstrap/genesis-primer.md (when written); ADR-0017

## APR-0006 — Genesis Slack posts use a bounded, Genesis-only token
Status: approved
Decided by: CEO
Your answer: "b" (bounded Genesis-only scope)
Applies to: bootstrap/genesis-runbook.md (when written). The token is revoked when Genesis ends.

## APR-0007 — Privacy wins over critical complexity
Status: approved
Decided by: CEO
Your answer: "a" (privacy always wins; the CEO can override with explicit confirmation)
Applies to: contracts/policy/privacy.yaml; ADR-0003

## APR-0008 — CISO escalates P1 directly to the CEO
Status: approved
Decided by: CEO
Your answer: "a" (direct CISO to CEO)
Applies to: contracts/policy/escalation.yaml (when written); ADR-0007

## APR-0009 — The COO is the event dispatcher
Status: approved
Decided by: CEO
Your answer: "b" (COO)
Applies to: design/event-bus.md (when written); ADR-0008

## APR-0010 — Archive is local and encrypted until Phase 2; no AWS in the pilot
Status: approved
Decided by: CEO
Your answer: "b" (local encrypted archive until Phase 2)
Applies to: contracts/policy/archive.yaml (when written); ADR-0012

## APR-0011 — Archive uses S3 Object Lock (Compliance) with lifecycle to Glacier
Status: approved
Decided by: CEO
Your answer: "Object Lock Compliance with lifecycle to Glacier"
Applies to: contracts/policy/archive.yaml (when written); ADR-0012. Phase 2 only (see APR-0010).

## APR-0012 — One ADR per core decision
Status: approved
Decided by: CEO
Your answer: "one per core decision"
Applies to: decisions/adr/ (the ADR set)

## APR-0013 — Append-only logs plus state snapshots
Status: approved
Decided by: CEO
Your answer: "b" (state snapshots plus append-only logs)
Applies to: design/memory-and-data.md (when written); ADR-0011

## APR-0014 — Heartbeat files are renamed without spaces
Status: approved
Decided by: CEO
Your answer: "yes"
Applies to: agent-files/**/HEARTBEAT-*.md

## APR-0015 — Quiet hours use AST
Status: approved
Decided by: CEO
Your answer: "ast"
Applies to: ops/notification-strategy.md (when written)

## APR-0016 — Transient specialists are prompt templates
Status: approved
Decided by: CEO
Your answer: "prompt template"
Applies to: agent-files/transient/*/PROMPT.md; ADR-0010

## APR-0017 — CKO heartbeat is part of Phase 1
Status: approved
Decided by: CEO
Your answer: "yes from phase 1"
Applies to: agent-files/executive/cko/ (HEARTBEAT); design/agent-lifecycle.md

## APR-0018 — Cloud cheap model is gemini-3.8-flash-medium
Status: approved
Decided by: CEO
Your answer: "gemini-3.8-flash-medium" (the Claude Haiku 5.5 toggle is NOT approved; see PENDING P-01)
Applies to: contracts/models/aliases.yaml (cloud-cheap)

## APR-0019 — Local primary model is llama3.1:8b
Status: approved
Decided by: CEO
Your answer: "approve llama3.1:8b to be the local"
Evidence: research/spikes/SPK-06-local-model-on-vm.md (model ran on the VM, about 5.3 GB resident)
Supersedes: the size part of APR-0004 (12–14B). The new primary is 8B. APR-0004 is not edited.
Applies to: contracts/models/aliases.yaml (local-primary, triage)

## APR-0020 — Local backup model is Qwen 2.5 14B
Status: approved
Decided by: CEO
Your answer: "qwen2 as backup to it"
Applies to: contracts/models/aliases.yaml (local-backup)
Open: the exact tag must be confirmed (PENDING P-08).

## APR-0021 — Cloud-cheap can be switched by a provider field (Haiku 5.5 toggle)
Status: approved
Decided by: CEO
Your answer: "CEO: yes" to the proposal in P-01
Applies to: contracts/models/aliases.yaml (cloud-cheap, options list). Default stays gemini-3.8-flash-medium (APR-0018).

## APR-0022 — Minimum Genesis seed set
Status: approved
Decided by: CEO
Your answer: "CEO: yes" to the proposal in P-02: ceo-soul, ceo-identity, 2026-vision, constitution, genesis-interview-answers, health-baseline. Everything else is generated.
Applies to: bootstrap/genesis-primer.md, bootstrap/genesis-runbook.md (when written); APR-0005

## APR-0023 — ADRs required before Genesis
Status: approved
Decided by: CEO
Your answer: "CEO: yes" to the proposal in P-04: ADR-0003 (privacy), ADR-0004 (triage), ADR-0007 (CISO escalation), ADR-0016 (per-domain access). The rest follow after Genesis.
Applies to: decisions/adr/
## APR-0024 — Model IDs for Opus, GPT, and Gemini are correct
Status: approved
Decided by: CEO
Your answer: "CEO: yes, all correct" (P-06)
Applies to: aliases.yaml (genesis-brain, cloud-reasoning-high: claude-opus-5-5; cloud-code: GPT-6-Luna; cloud-cheap: gemini-3.8-flash-medium)
Note: no provider probe is recorded in research/spikes/ for these three yet. Only SPK-06 (local) has evidence.

## APR-0025 — Local backup model is qwen3.5:latest (digest 6488c96fa5fa)
Status: approved
Decided by: CEO
Your answer: installed models, "llama3.1:8b is ok", "these are my current local models i might change them later"
Evidence: `ollama list` output recorded in contracts/models/aliases.yaml
Supersedes: APR-0020 (the qwen2.5 14B tag). APR-0020 is not edited.
Applies to: contracts/models/aliases.yaml (local-backup)

## APR-0026 — gemma4:latest (digest c6eb396dbd59) is installed, not assigned to a route
Status: approved
Decided by: CEO
Your answer: installed; no role assigned yet
Applies to: nothing routed. It may be evaluated later under a new spike, and assigned only by a new APR entry.

## APR-0027 — Local model tags are pinned by digest in the aliases file
Status: approved
Decided by: CEO
Your answer: "i might change them later as I do upgrades"
Rule: a model change is a new APR entry plus an edit to aliases.yaml. Tags such as :latest move, so the digest is what the record uses.

## APR-0028 — CoS owns the combined calendar view
Status: approved
Decided by: CEO
Your answer: "the answer is CoS" (P-03, option a)
Meaning: CoS builds and holds the single combined calendar. It reads family events from CFA and personal events from CLO. It is the one place where conflicts across domains are checked.
Not decided here: which agent may WRITE a calendar entry (see P-10).
Applies to: design/ (calendar section, when written); agent-files/executive/cos/

## APR-0029 — The three draft ADRs are approved as decisions
Status: approved
Decided by: CEO
Your answer: "approve" (P-07)
Decisions:
  1. Per-domain access instead of universal symlinks (ADR-0016)
  2. OpenClaw is the initial runtime (ADR-0014)
  3. Repo, runtime, and seed are separate (ADR-0015)
Applies to: decisions/adr/ADR-0014, ADR-0015, ADR-0016 (the text is still to be written)

## APR-0030 — CoS is the only agent that writes calendar entries
Status: approved
Decided by: CEO
Your answer: "ok cos handles my calendar, approve" (P-10, option a)
Meaning: only CoS creates, changes, or deletes calendar entries. Other agents send CoS a request.
The COO is the front door: it receives your request, routes it, and relays the result. It does not write calendar entries.
Reason for the split: the COO holds conversation context and is already the single point of failure (see design/). Scheduling conflicts need the full picture, which belongs to CoS.
Applies to: decisions/adr/ (none directly); agent-files/executive/cos/ and agent-files/executive/coo/ (when written)

## APR-0031 — Google Calendar is the calendar store
Status: approved
Decided by: CEO
Your answer: "google calendar" (P-11)
Open consequence: calendar entries are personal data stored with a cloud provider. What may be stored there is a separate decision (PENDING P-12).
Applies to: design/ (calendar section, when written); contracts/channels.yaml or a calendar contract (when written)

## APR-0032 - Calendar content in Google: titles only for now
Status: approved
Decided by: CEO
Your answer: "P-12 should be titles only for now, i should be able to change this later ... i approve"
Meaning: Google Calendar stores event titles, start, and end. Details, locations, attendees, and health or family notes stay local. High-privacy events appear in Google as "busy" (option a of P-12).
Changeable: yes. A change is a new APR entry plus an edit to contracts/policy/calendar.yaml.
Applies to: contracts/policy/calendar.yaml; guides/calendar-gcalcli.md

## APR-0033 - ADR-0003 accepted (privacy gate enforced in code)
Status: approved
Decided by: CEO
Your answer: "I approve ADR-003 that you decided"
Applies to: decisions/adr/ADR-0003-privacy-gate-in-code.md (status changed to accepted)

## APR-0034 - Calendar event naming standard (mandate)
Status: approved
Decided by: CEO
Your words: "every calendar event has a prefix name and id ... CHO - Doctor Appointment - 10202026-0001 ... this is a mandate"
Format: <DOMAIN> - <Title> - <MMDDYYYY>-<NNNN>
Example: CHO - Doctor Appointment - 10202026-0001
Who assigns: CoS, the only writer of calendar entries (APR-0030). No other agent creates an event name.
Interpretation still to confirm: see P-15 (date order, ID scope, domain codes for non-domain events).
Changeable: yes. A change is a new APR entry plus an edit to contracts/policy/calendar.yaml.
Applies to: contracts/policy/calendar.yaml; guides/calendar-gcalcli.md

## APR-0035 - Calendar naming details (P-15)
Status: approved
Decided by: CEO
Your answer: "yes to your suggestions, so CSO and CFA for domain, approved" and "p-15 is a yes"
Meaning:
  1. Date order: MMDDYYYY (10202026 = October 20, 2026).
  2. ID scope: the four-digit counter restarts at 0001 for each date.
  3. Domain codes: CHO, CSP, CDO, CFO, CFA, CLO, CSO, CCO. Non-domain codes: COO and COS.
     The meaning of each domain code is in APR-0037.
Closes: P-15
Changeable: yes. A change is a new APR entry plus an edit to contracts/policy/calendar.yaml.
Applies to: contracts/policy/calendar.yaml; guides/calendar-gcalcli.md

## APR-0036 - Triage latency accepted for now (P-14, option a)
Status: approved
Decided by: CEO
Your answer: "for p-14 is a, let's accept the 20 seconds for now, as i dont have the machine available to test. so proceed as if this test is completed we will adjust later."
Meaning: triage may take about 20 seconds on the VM (SPK-06: 3.68 tokens per second). SPK-08 (smaller models) is not run for now.
Closes: P-14
Changeable: yes, when the machine is available to test. A change is a new APR entry.
Applies to: research/spikes/SPK-06-local-model-on-vm.md; contracts/models/aliases.yaml

## APR-0037 - Meaning of the domain codes (corrects how APR-0035 was read)
Status: approved
Decided by: CEO
Your words: "CFA is family domain, CFO is finance, csoc should not exists anywhere, CSO is social, I think i had it reverse when i answer before."
Meaning:
  CHO = Health, CSP = Spirituality, CDO = Development, CFO = Finance, CFA = Family,
  CLO = Lifestyle, CSO = Social, CCO = Career.
  COO = Operations and COS = Staff, for events that belong to no domain.
  Social is CSO. Family is CFA.
Changeable: yes. A change is a new APR entry plus an edit to contracts/policy/calendar.yaml.
Applies to: contracts/policy/calendar.yaml; guides/calendar-gcalcli.md

## APR-0038 - Agent roster approved (design/roster.md)
Status: approved
Decided by: CEO
Your answer: "i approved sovereign_life_os_roster.md yes."
Meaning: the approved roster is design/roster.md, a hand-written source. Roster codes: CFA is Family, CSO is Social (APR-0037).
Applies to: design/roster.md; design/README.md; contracts/agents.yaml (generated from the roster)
Note: how agents.yaml is produced is approved in APR-0039.
Changeable: yes. A change is a new APR entry plus an edit to design/roster.md.

## APR-0039 - agents.yaml is generated from the roster (P-16)
Status: approved
Decided by: CEO
Your answer: "approve for p-16"
Meaning: design/roster.md is the only hand-written roster. contracts/agents.yaml is generated from it by scripts/verify/roster_to_agents.py. Nobody edits agents.yaml by hand. The validator (BLOCKING 13) fails if agents.yaml does not match the roster.
To add an agent: add its row to design/roster.md, run the script, add its folder under agent-files/, and record an APR entry.
Closes: P-16
Changeable: yes. A change is a new APR entry plus an edit to this rule.
Applies to: design/roster.md; contracts/agents.yaml; scripts/verify/roster_to_agents.py; scripts/verify/validate_repo.py

## APR-0040 - Model ID claude-haiku-5-5 confirmed (P-08)
Status: approved
Decided by: CEO
Your answer: "P-08 > yes" (after SPK-09: HTTP 200 from the API, and the CLI works with the model)
Meaning: the model ID claude-haiku-5-5 is confirmed as usable. Switching the active model is still APR-0021.
Closes: P-08
Changeable: yes. A change is a new APR entry.
Applies to: research/spikes/SPK-09-haiku-model-probe.md; contracts/models/aliases.yaml

## APR-0041 - Calendar token location confirmed (P-13)
Status: approved
Decided by: CEO
Your answer: "yes"
Meaning: the Google Calendar OAuth token lives on the VM only, at ~/.local/share/gcalcli/oauth, owner ubuntu, mode 600. It is never in the repo or in chat. Copying it to another machine needs a new APR entry.
Evidence: VM check on 2026-10-16. Mode was 664 and was changed to 600 (chmod), confirmed by stat.
Closes: P-13
Changeable: yes. A change is a new APR entry.
Applies to: guides/calendar-gcalcli.md ("Where the token lives"); ops/install-log.md

## APR-0042 - ADR-0002 approved: dual authority (P-18)
Status: approved
Decided by: CEO
Your answer: "Approved"
Meaning: ADR-0002 is accepted as written, including the tie-break. Operational authority is the COO; constitutional authority is the CSTO; neither outranks the other. When the CSTO vetoes a COO plan, nothing runs until the CEO decides.
Closes: P-18
Changeable: yes. A change is a new APR entry.
Applies to: decisions/adr/ADR-0002-dual-authority-model.md

## APR-0043 - Scenario catalogue approved, with changes to S-06 and S-07 (P-19)
Status: approved
Decided by: CEO
Your answer: "yes" to the proposed defaults, with changes to S-06 and S-07
Meaning: design/scenarios.md is approved.
- S-06 (calendar unreachable): the event is kept local and not written to Google. It is retried every 5 minutes until it completes. After 5 failed attempts the problem goes to the COO, who has the CEO check it. Retries continue after that until it completes.
- S-07 (Google token revoked): this is an alert that must be fixed. The CIO reports it in its Slack channel.
- The CIO's Slack channel is also the notice channel for S-01, S-14 and S-20. This was applied from the S-07 answer and is recorded here for CEO confirmation or change.
Closes: P-19
Changeable: yes. A change is a new APR entry.
Applies to: design/scenarios.md

## APR-0044 - Calendar adds and deletes: routing (refines APR-0030)
Status: approved
Decided by: CEO
Your answer: "CHO decides, goes straight to CoS to execute. No approval from me except for deletes. COO notifies me on each add."
Meaning: a chief's calendar add goes directly to the CoS for execution. The CoS stays the only writer (APR-0030). The COO notifies the CEO when an add is written. Every delete needs the CEO's approval first.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: decisions/APPROVALS.md APR-0030 (unchanged); design/routing-and-privacy.md (when written); P-20

## APR-0045 - Slack exemption from the privacy rule until an in-house app exists
Status: approved
Decided by: CEO
Your answer: "We are going to need an exemption for Slack until we develop our own in-house app. Slack is the communication channel, so it is OK to have private data there. The Slack channels are fully private, even though the service is cloud."
Meaning: private data may be posted in private Slack channels until the in-house app exists. This covers posting to Slack only. It does not allow sending that data to a cloud model: the privacy gate still applies (APR-0007).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: contracts/policy/privacy.yaml (channels block); P-22

## APR-0046 - Agent instructions are written by the CSTO from approved rules (P-20)
Status: approved
Decided by: CEO
Your answer: "P-20 yes"
Meaning: Aurelius (CSTO) turns approved rules into one instruction draft per chief. Limits: it writes only from approved APR entries and adds no new rules; each rule cites its APR number; each draft is approved by the CEO before use; the CISO checks the tool permissions in each draft. A script generates the rules index from APPROVALS.md first.
Closes: P-20
Changeable: yes. A change is a new APR entry.
Applies to: design/agent-lifecycle.md (when written); agent-files/ (drafts after approval)

## APR-0047 - LLM call log approved, with a CISO leak check added (P-21)
Status: approved
Decided by: CEO
Your answer: "P-21 yes, but also need to flag where the CISO looks for possible sensitive data leaks and reports"
Meaning: the LLM call log design in P-21 is approved for building later (exact request and response per call, local and cloud, outside git). Added requirement: the CISO checks the log for possible sensitive-data leaks and reports them. What is scanned, how often, and who receives the report is set out in P-24.
Closes: P-21 (design approved; build later)
Changeable: yes. A change is a new APR entry.
Applies to: design/observability-and-cost.md (when written); P-24

## APR-0048 - Slack model: one app, display name per message, one channel per agent (P-22)
Status: approved
Decided by: CEO
Your answer: "P-22 yes. Slack shows display name. Each agent will have its own Slack channel."
Meaning: one Slack app, with each message shown under the agent's display name. Each agent has its own channel. The COO channel holds only the CEO and the COO. The privacy exemption in APR-0045 applies to these channels.
Closes: P-22
Changeable: yes. A change is a new APR entry.
Applies to: contracts/policy/privacy.yaml (channels block); P-23

## APR-0049 - CISO sensitive-data leak check: scope, schedule, recipient (P-24)
Status: approved
Decided by: CEO
Your answer: "1. scan all. 2. schedule weekly. 3. yes, report to me directly."
Meaning:
- Scope: the CISO scans all sources: the LLM call log (P-21), Slack posts, and calendar entries.
- Schedule: once a week.
- Recipient: the CISO reports possible sensitive-data leaks directly to the CEO.
Closes: P-24
Changeable: yes. A change is a new APR entry.
Applies to: design/security-and-network.md (when written); P-21 (APR-0047); APR-0008 (direct CISO line)

## APR-0050 - What the CEO sees of agent-to-agent communication (P-23)
Status: approved
Decided by: CEO
Your answer: "p23 yes"
Meaning: the CEO sees every cross-agent message that changes something real (calendar add, budget change, delete), posted in the sender's and the receiver's channel. Replies go back to the requester's channel. Every failure, escalation and retry limit goes to the COO channel. Routine reads, status checks and retries under the limit are not posted; they stay in the LLM call log (APR-0047), which the CEO can open at any time.
Closes: P-23
Changeable: yes. A change is a new APR entry.
Applies to: APR-0044 (calendar announcements), APR-0048 (Slack channels), APR-0047 (call log)

## APR-0051 - CHO communication scenarios: P-25 answers (therapy owner, alarms, supplements, meal model)
Status: approved
Decided by: CEO
Your answer: "CSP proposes, CHO owns. 1: CHO. 2: CHO. 3: therapy name is ok. 4: CIO, he will need the skill to set up alarms; we only configure calendar bot alarms. 5: yes. 6: local model for now, we can change this later."
Meaning:
- Therapy owner: CSP proposes the practices that serve mental clarity. CHO owns them: the therapy log, the records, and any health-related safety.
- Therapy calendar entries show the therapy name in the title (titles only, APR-0032).
- Alarms: the CIO owns alarm changes. The CIO needs a skill that sets device alarms. Until that skill exists, the only alarms that can be set are calendar-bot alarms.
- Supplements: CHO may change timing freely. A dose change needs a doctor or pharmacist check first (C-04).
- Meal plans: the local model drafts them for now. This can be changed later by a new APR entry.
Closes: P-25
Changeable: yes. A change is a new APR entry.
Applies to: design/cho-scenarios.md (C-01 to C-06); roster (CIO alarm role); P-25 closed

## APR-0052 - Loop 1 runs cloud-only on synthetic data (time-boxed exception)
Status: approved
Decided by: CEO
Your answer: "1. yes" (to the Loop 1 exception record proposed on 2026-10-22)
Meaning:
- Scope: Loop 1 only. Four agents: COO, CHO, CoS, CFO.
- Model: every agent uses openai/gpt-6-luna through OpenClaw's OpenAI provider, as both the default and the utility model.
- Data: synthetic only. No file from lifeos-seed/ is copied, mounted or rendered onto the Loop 1 host. No real personal data is typed into Loop 1 Slack channels.
- Suspended for Loop 1 only: APR-0018 and APR-0021 (cheap cloud model), APR-0051 (meal drafts on the local model), APR-0031 (Google Calendar, see APR-0054), APR-0047 and APR-0049 (CISO leak scan; the CEO checks by hand instead), and the router path of ADR-0003 and ADR-0004 (router, privacy gate and CLI adapters are not used).
- Not changed: contracts/models/aliases.yaml. The triage alias stays local (APR-0001).
- Expiry: when Loop 1 closes or on 2026-11-15, whichever comes first. After expiry the suspended entries apply again, unless a new APR entry changes them.
Changeable: yes. A change is a new APR entry.
Applies to: decisions/adr/ADR-0018-loop-1-cloud-only-exception.md; the Loop 1 OpenClaw config

## APR-0053 - Loop 1 Slack: one app, each agent posts under its own name (must be proven)
Status: approved
Decided by: CEO
Your answer: "you are recommending 1 app on slack and each agent post with their identity? we need to prove that can be achieved otherwise we will need different apps in slack."
Meaning:
- Loop 1 aims at APR-0048: one Slack app; each agent posts under its own display name and icon, in its own channel. Only the COO accepts requests from the CEO.
- This is proven by a test before Loop 1 (SPK-10, P-27). OpenClaw's Slack docs say the chat:write.customize scope lets outgoing messages use the active agent's name and icon.
- If the test fails, each Loop 1 agent gets its own Slack app (the shape SPK-04 proved), and APR-0048 is changed by a new APR entry.
Changeable: yes. A change is a new APR entry.
Applies to: research/spikes/SPK-10-slack-one-app-display-names.md; Slack app setup for Loop 1

## APR-0054 - Loop 1 calendar is a local journal kept by the CoS
Status: approved
Decided by: CEO
Your answer: "3. yes to your recommendation"
Meaning:
- Loop 1 makes no Google Calendar writes. The CoS keeps a calendar journal file in its own runtime workspace (never in the repo) and is its only writer (APR-0030).
- Each entry is named per APR-0034 and APR-0035 and carries a status.
- Google Calendar (APR-0031) is added in Loop 2. How the journal works with Google (retries, holds, duplicate checks) is open as P-28.
Changeable: yes. A change is a new APR entry.
Applies to: Loop 1 CoS instructions; tests/scenario/bad-sleep-reschedule.md

## APR-0055 - Loop 1 agent instructions: drafted by the AI in the CSTO role, approved as one set
Status: approved
Decided by: CEO
Your answer: "4. yes"
Meaning:
- For the four Loop 1 agents, the AI writes the instruction files in the CSTO role: only from approved APR entries, no new rules, and each rule cites its APR number (as APR-0046 requires).
- The CEO approves the four sets once, together, before first use.
- The tool check that APR-0046 gives to the CISO is done by the AI with the health check, because no CISO agent runs in Loop 1.
Changeable: yes. A change is a new APR entry.
Applies to: agent-files for COO, CHO, CoS and CFO (Loop 1 only)

## APR-0056 - Loop 1 cost limits
Status: approved
Decided by: CEO
Your answer: "5. yes"
Meaning:
- Each scenario run has a ceiling of 0.05 USD. A run that reaches it stops and is recorded as a failure.
- Provider alert at 1 USD per day; monthly limit of 5 USD for the life-os project.
Changeable: yes. A change is a new APR entry.
Applies to: OpenAI project settings; the health check; tests/scenario/bad-sleep-reschedule.md

## APR-0057 - A calendar move is not a delete (refines APR-0044)
Status: approved
Decided by: CEO
Your answer: "for step 2. I approve your (a) Recommended"
Meaning:
- A move asked for by the CEO, or by the chief that owns the entry, is not a delete. It needs no CEO approval.
- The old entry stays in the record and is marked moved. The new entry is written under its own name (APR-0034).
- Removing an entry with no replacement is a delete and still needs the CEO's approval first (APR-0044).
Changeable: yes. A change is a new APR entry.
Applies to: CoS and CHO instructions; the calendar journal (APR-0054); Google Calendar writes in Loop 2

## APR-0058 - Loop 1 instruction set v1.1 and v1.2 (amends the set approved under APR-0055)
Status: approved
Decided by: CEO
Your answer: "i approved: Proposed fix (instruction set v1.1, needs your approval under APR-0055)." and "appproved step 3 also"
Meaning:
- v1.1, all four agents: whoever starts a change and was given no event ID creates one: <run ID>-<agent id>-<NN>, counting from 01 within the run. An event ID is never reused.
- v1.2, all four agents: the move rule of APR-0057.
- v1.2, CoS: a journal line is never edited or removed. A move appends the old entry again with status moved, then the new entry with status written. Both carry the run ID and event ID.
- v1.2, COO: the summary to the CEO names every agent that changed something, taken from their replies (APR-0050).
- The source of the set is deploy/loop1/loop1-agent-files.sh. The VM workspaces must match it.
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop1/loop1-agent-files.sh; Loop 1 agent workspaces

## APR-0059 - Agent sessions reset daily at 04:00 AST
Status: approved
Decided by: CEO
Your answer: "yes to: agent’s session reset daily at 04:00 AST"
Meaning:
- OpenClaw config session.reset is mode daily, atHour 4. The hour is the gateway host's local time; the VM runs on AST (America/Santo_Domingo).
- Each agent starts a fresh conversation every day at 04:00. Agent state lives in the state files, not in chat history, so nothing that matters is lost.
- Reason: with no reset, cross-agent messages pile up in each agent's main session (the CoS main session reached 57k tokens on 2026-10-22). That raises the cost of every turn and lets old runs steer new ones.
- Between scenario runs the main sessions are also cut to one line with openclaw sessions compact (synthetic data only; see guides/loop1-baseline.md section 7).
Changeable: yes. A change is a new APR entry.
Applies to: OpenClaw config (session.reset); Loop 1 scenario procedure

## APR-0060 - Loop 1 model runtime pinned to OpenClaw (closes P-30)
Status: approved
Decided by: CEO
Your answer: "1. yes, wonder if that's going to be a problem for our life-os system"
Meaning:
- For openai/gpt-6-luna the runtime is set to openclaw: agents.defaults.models["openai/gpt-6-luna"].agentRuntime.id = "openclaw".
- Without it, OpenClaw chose the codex harness on its own ("implicit") partway through the 2026-10-22 tests. Same model and billing, but a harness that can change under a test breaks repeatability.
- No conflict with the life-os design: the "codex" in contracts/models/aliases.yaml is the Codex CLI adapter (SPK-05, bypassed in Loop 1 by ADR-0018), not this runtime.
Changeable: yes. A change is a new APR entry.
Applies to: OpenClaw config on the Loop 1 VM; deploy/loop1/health-check.py

## APR-0061 - Memory search and dreaming off for Loop 1
Status: approved
Decided by: CEO
Your answer: "2. yes"
Meaning:
- memory.search.enabled is false and plugins.entries.memory-core.config.dreaming.enabled is false.
- Memory search sends agent text to OpenAI for embeddings (115 requests on 2026-10-23), a cloud path outside the privacy gate (ADR-0003). Dreaming is a nightly model sweep that rewrites agent memory, which conflicts with append-only history (ADR-0011).
- Loop 1 agents keep their state in state files, so neither feature is needed.
- What memory LifeOS should have is open as P-32.
Changeable: yes. A change is a new APR entry.
Applies to: OpenClaw config on the Loop 1 VM; deploy/loop1/health-check.py

## APR-0062 - Loop 1 Slack: one app per agent (changes APR-0048)
Status: approved
Decided by: CEO
Your answer: "ok, (a) is approved, proceed"
Meaning:
- Each Loop 1 agent (COO, CHO, CoS, CFO) has its own Slack app, bot token and channel. This is the fallback written into APR-0053; it replaces the one-app part of APR-0048.
- Why: with one app, only replies to a routed message showed the agent's name and icon. A post an agent made with its message tool after a handoff showed the app name (SPK-10, first run).
- Each agent still has its own channel (APR-0048, unchanged).
- The tokens stay in ~/loop1/slack.env on the VM and never in the repo.
Closes: P-27
Changeable: yes. A change is a new APR entry.
Applies to: research/spikes/SPK-10-slack-one-app-display-names.md; guides/loop1-baseline.md section 7.8; Slack setup for Loop 1

## APR-0063 - Any agent can be addressed; the COO is the normal door (closes P-33)
Status: approved
Decided by: CEO
Your answer: "I was expecting that I can order any agent at any time. but mostly i will only talk to coo and he will handle the rest of the communication."
Meaning:
- The CEO may message any agent in its own channel at any time (option a of P-33). Normally the CEO talks to the COO, who routes to the chiefs and relays the result.
- The Loop 1 channel allowlists keep the CEO's mentions allowed in all four agent channels.
- APR-0048 is otherwise unchanged: each agent has its own channel and the COO channel holds only the CEO and the COO.
- How much context the COO builds up when it routes everything is a design question, kept open in P-32.
Closes: P-33
Changeable: yes. A change is a new APR entry.
Applies to: Slack channel allowlists; P-32

## APR-0064 - Loop 1 instruction set v1.3 (Slack-driven runs)
Status: approved
Decided by: CEO
Your answer: "v1.3 approved"
Meaning:
- COO: after sessions_send, wait with timeoutSeconds 240 and treat the reply as the result; do not ask other agents to confirm and do not read their sessions. Answer the CEO once, as the final answer, and never post with the message tool in the channel it answers in. A reply that arrives after the answer gets one line starting "Late reply:". Every FAILURE message goes into the answer to the CEO.
- CHO, CoS and CFO: after a real change, or after sending a request that asks for one, post one line in their own Slack channel with the message tool (who did what, event ID), once per event ID. Failures go to the COO as a sessions_send message starting FAILURE, not posted by the agent. (APR-0050)
- Why: loop1-scn-007 (first run from Slack) gave a premature "blocked" answer, a late report that woke the COO twice, two duplicate summaries and two incomplete-turn errors, and nothing in the CHO and CoS channels.
- The lines are appended by deploy/loop1/loop1-v13-upgrade.sh. The channel IDs are read from ~/loop1/slack-channels.env on the VM and are not stored in the repo.
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop1/loop1-v13-upgrade.sh; the four AGENTS.md files on the VM; tests/scenario/bad-sleep-reschedule.md

## APR-0065 - Loop 1 instruction set v1.4 (wait for the result; answer once)
Status: approved
Decided by: CEO
Your answer: "v1.4 approved."
Meaning:
- CHO: when it asks another agent for a change, it waits (timeoutSeconds 120) and treats the reply as the result. It reports done only from that reply. If the wait ends with no reply, it reports "no reply from <agent>" and sends the COO a FAILURE message.
- CHO, CoS and CFO: when another agent's message asks them to do something, their answer to that message is their report. They do not also send a separate sessions_send message about it to that agent or to the COO. Failures still go to the COO as FAILURE messages (v1.3).
- This changes one rule of instruction set v1 (wording of APR-0044 and APR-0050): the CoS no longer sends the COO a second message after a calendar add. The requester's report carries the result to the COO, and the CEO still sees the CoS's own-channel line (APR-0050).
- Why: loop1-scn-010 (Slack run). The CHO reported "pending" while the CoS had already written the move, the COO told the CEO "pending" and named only the CHO, and the CoS's confirmation to the CHO failed twice (SESSION_WORK_START_CHANGED).
- The lines are appended by deploy/loop1/loop1-v14-upgrade.sh (AGENTS.md only; skips agents already on v1.4).
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop1/loop1-v14-upgrade.sh; the CHO, CoS and CFO AGENTS.md files on the VM; tests/scenario/bad-sleep-reschedule.md

## APR-0066 - Loop 1 instruction set v1.5: the COO carries the whole task in its handoff (closes P-34)
Status: approved
Decided by: CEO
Your answer: "v1.5 is approved"
Meaning:
- The COO puts the whole task in the sessions_send body in plain words (what to do, the dates and times, the run ID). It never tells an agent to find the task in its own history or queue.
- If an agent replies that it cannot find the task details, the COO resends once with the full details inline and treats that reply as the result. It reports the retry to the CEO only if the resend also fails.
- Why: in loop1-scn-011 and loop1-scn-013 the CHO found no task details on the COO's first routed message (011 wrote nothing; 013 needed a resend and showed the CEO a FAILURE note).
- The line is appended by deploy/loop1/loop1-v15-upgrade.sh (COO AGENTS.md only). Its text cites P-34, the proposal this entry closes.
Closes: P-34
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop1/loop1-v15-upgrade.sh; the COO AGENTS.md file on the VM; tests/scenario/bad-sleep-reschedule.md

## APR-0067 - Loop 1 instruction set v1.6: the CoS reports an acknowledgement error as delivered, not as FAILURE (P-35 stays open)
Status: approved
Decided by: CEO
Your answer: "Keep P-35 open and change the CoS's wording."
Meaning:
- When the CoS sends a message to a waiting agent and the acknowledgement fails (a session-start error or SESSION_WORK_START_CHANGED), it does not report FAILURE to the COO. It reports "delivered; acknowledgement error (P-35)" and says whether the receiving agent has replied with the content.
- The CoS does not resend in that case, to avoid duplicates. FAILURE is for a message that was not sent, or where the receiving agent says it did not get the content.
- This changes the wording only. It does not fix the cause. P-35 stays open.
- Applied by deploy/loop1/loop1-v16-upgrade.sh (CoS AGENTS.md only).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop1/loop1-v16-upgrade.sh; the CoS AGENTS.md file on the VM.

## APR-0068 - P-35 closed: SESSION_WORK_START_CHANGED is a retryable timing race
Status: approved
Decided by: CEO
Your answer: "close p-35 and proceed"
Meaning:
- The error comes from OpenClaw's session ingress (dist/work-start-error and dist/ingress-drain): a message that reaches a session while that session is starting work fails with "Session ... changed while starting work. Retry." and is retried. It is dropped only at the retry limit, logged as session-start-conflict-retry-limit.
- The gateway logs for 2026-10-24 and 2026-10-25 have no such drop. In every run from 010 to 019, the CHO received the CoS's content.
- The CoS sees the first failed attempt and reports it. Instruction set v1.6 (APR-0067) already reports it as "delivered; acknowledgement error", not FAILURE. No further change.
- Reopen if a session-start-conflict-retry-limit line appears, or if an agent does not receive a reply's content.
Closes: P-35
Changeable: yes. A change is a new APR entry.
Applies to: decisions/PENDING.md; the CoS AGENTS.md (v1.6, unchanged).

## APR-0069 - Scenario bad-sleep-reschedule closed for Loop 1
Status: approved
Decided by: CEO
Your answer: "Proposal A: is approved let's close it. Claude will review the logs to have the final decision" (to the VM agent, 2026-10-25), then "proceed" after Claude's log review.
Meaning:
- The scenario is closed on pass criteria 1 to 5. Clean Slack pass: loop1-scn-019 under instruction set v1.6 (one run per agent; the COO named the CHO and the CoS; numstat 2 0; no late reply, no FAILURE note). CLI passes: runs 003 to 006.
- Criterion 6 (under 0.05 USD per run) was not measured from 2026-10-24 on; deferred by the CEO. Measured earlier: about 0.047 USD (run 007), at most about 0.020 USD (run 010).
- Claude's log review covered runs 015 to 019 against the CoS journal diff, the CHO health plan, the three Slack channels and the gateway log.
- This closes the scenario, not Loop 1. Closing Loop 1 ends the APR-0052 exception and needs its own CEO sign-off.
Changeable: yes. A change is a new APR entry.
Applies to: tests/scenario/bad-sleep-reschedule.md; deploy/loop1/LOOP1-CLOSE-RECORD.md

## APR-0070 - SPK-03 deferred
Status: approved
Decided by: CEO
Your answer: "proposal C: lets defer I dont not expect to do any docker isolation for a while." (to the VM agent, 2026-10-25)
Meaning:
- SPK-03 stays partial. Loop 1 checks passed (file canary, shell refusal, transcript refusal with a cloud model). JavaScript Code Mode and the Docker sandbox were not tested and are not scheduled.
Changeable: yes. A change is a new APR entry.
Applies to: research/spikes/SPK-03-workspace-isolation.md

## APR-0071 - Loop 1 closed; the cloud-only exception ends
Status: approved
Decided by: CEO
Your answer: "close loop 1"
Meaning:
- Loop 1 is closed on 2026-10-25. The close record is deploy/loop1/LOOP1-CLOSE-RECORD.md.
- APR-0052 and ADR-0018 expire now. The entries APR-0052 suspended apply again (APR-0018, APR-0021, APR-0051, APR-0031, APR-0047, APR-0049, and the router path of ADR-0003 and ADR-0004), unless a new APR entry changes them.
- The Loop 1 agents ran on openai/gpt-6-luna only under that exception, so the Loop 1 gateway stays stopped. Running the agents again needs a new APR entry.
- Open items move to Loop 2: P-26, P-28, P-31, P-32, P-37. P-36 (04:00 reset check) stays pending.
Closes: Loop 1. Ends: APR-0052, ADR-0018.
Changeable: yes. A change is a new APR entry.
Applies to: decisions/adr/ADR-0018-loop-1-cloud-only-exception.md; deploy/loop1/LOOP1-CLOSE-RECORD.md; deploy/loop1/STATE.md; the Loop 1 gateway on the VM

## APR-0072 - Calendar journal: 14-day active window, monthly archive (P-28, SD-004)
Status: approved
Decided by: CEO
Your answer: "yes" (to SD-004, 2026-10-25)
Meaning:
- The active calendar journal holds future entries, the last 14 days and anything not yet pushed to Google.
- Older lines move once a month to state/archive/calendar-YYYY-MM.md. The workspace git keeps the full history; nothing is deleted.
- The move runs in code, not in the model (ADR-0008, ADR-0011). The journal stays append-only (APR-0054, APR-0057).
- The rest of P-28 (status set, push job) is still open.
Changeable: yes. A change is a new APR entry.
Applies to: P-28; the CoS calendar journal in Loop 2; research/sandbox/2026-10-25-agy/P-28-calendar-sync.md

## APR-0073 - Loop 2 runs cloud-only on synthetic data (time-boxed exception)
Status: approved
Decided by: CEO
Your answer: "cloud only, the local model will be byoass for a future implementation due to technicly issues slowing down the progress. so perform with synthetic data-only on your own"; end date 2026-12-31: "Approved"; who runs it: "i will execute your guidilines and intrcutions from ubunut user, le't's leave the sandbiox for other tasks"; calendar: "it does not matter use google."; cost: "let's dont worry about cost ight no, defere for later." (2026-10-25)
Meaning:
- Loop 2 agents run on openai/gpt-6-luna through OpenClaw, cloud-only. Local model work is deferred.
- Data: synthetic only, under the same data rules as APR-0052. No real personal data in the agents' state or in Loop 2 Slack posts.
- The entries APR-0052 suspended are suspended again for Loop 2 (APR-0018, APR-0021, APR-0051, APR-0047, APR-0049, and the router path of ADR-0003 and ADR-0004), except APR-0031: Loop 2 writes to Google Calendar (P-28).
- Synthetic events may be written to the CEO's Google Calendar. Every delete still needs the CEO's approval (APR-0044).
- The CEO starts the gateway and runs the tests from the main VM account, following Claude's instructions. The sandbox account and its agent do not run the gateway and have no keys.
- Cost limits for Loop 2 are deferred (P-31). APR-0056 was for Loop 1. The OpenAI project limit stays as set in the OpenAI project settings.
- Expiry: when Loop 2 closes or on 2026-12-31, whichever comes first.
Changeable: yes. A change is a new APR entry.
Applies to: the Loop 2 OpenClaw setup on the VM; deploy/loop1/STATE.md; P-28; P-31

## APR-0074 - Moves and deletes by event ID use the Google Calendar REST API; gcalcli stays
Status: approved
Decided by: CEO
Your answer: "i accept your proposal. however don't remove gcalc and dont remove the guides we created for it. we should have a script in the repo for each scenario if we are goind to be using python for this." (2026-10-25)
Evidence: test on the VM, 2026-10-25. gcalcli 4.5.1 has no ID option: delete and edit take search text, and edit is interactive. The Google Calendar REST API created, moved, read and deleted one test event by its Google event ID.
Meaning:
- Moves and deletes by Google event ID go through the Google Calendar REST API, run by Python scripts in scripts/gcal/. Reads stay on gcalcli.
- gcalcli stays installed and documented (guides/calendar-gcalcli.md, APR-0041). It is not removed. It remains the fallback and the tool for reads and for actions by title.
- Every calendar scenario has its own script in the repo: list, find by title, get by ID, create, move, delete, and a round-trip test. No ad hoc scripts on the VM for these.
- The scripts use the existing gcalcli login (same file, same rules as APR-0041). No new credential.
- Rules the scripts enforce: only title, start and end go to Google (APR-0032); every title follows the mandate (APR-0034, APR-0035, APR-0037); only mandated, single events are moved or deleted, so personal events are never touched; every delete needs the CEO's approval first (APR-0044) and a matching title; no duplicate titles; every write script has --dry-run.
- Create: the repo also has a REST create script, because it returns the Google event ID that the journal records. Which tool the sync runner uses for create is decided when the runner is built (P-28).
- Not covered here: the sync runner itself, and how a high-privacy event shows as busy (APR-0032) alongside the mandated title. Both stay in P-28.
Closes: none (P-28 stays open)
Changeable: yes. A change is a new APR entry.
Applies to: scripts/gcal/; tests/unit/test_gcal_scripts.py; guides/calendar-rest-api.md; guides/calendar-gcalcli.md; decisions/PENDING.md (P-28)

## APR-0075 - Instruction set v1.7: the CHO's exact sessions_send call to the CoS; the CoS replies by answering
Status: approved
Decided by: CEO
Your answer: "1.7 approved" (2026-10-26)
Evidence: trajectory exports of the CHO and CoS sessions after runs loop2-scn-001 and loop2-scn-002 (2026-10-25 and 26), read on the VM and compared with the OpenClaw 2026.10.5 docs (concepts/session-tool.md, tools/subagents/tool-reference.md).
- In both runs the CHO's first sessions_send to the CoS set mode notify and watch true. watch was refused (forbidden: it needs status visibility, which the CHO does not have on the CoS session). notify only queues a message for the target's next turn and starts nothing (runStarted false). The CHO then tried mode resume, which is for paused native children, and was rejected. Only mode followup started a CoS turn (run 001 at 03:59:31 UTC, run 002 at 04:08:46 UTC). In run 002 one followup carried no task details, so the CoS could not act on it. This is the likely cause of the CoS running twice in run 018 too (not confirmed; run 018 was not exported).
- The CHO had not read the tool's declaration before calling it: describeCount stayed 0 until after the first errors, and its own reasoning said the schema was unknown. Our instructions never mentioned mode or watch.
- Every CoS sessions_send back to the CHO (1 in run 001, 3 in run 002) returned SESSION_WORK_START_CHANGED with sentBeforeError true: the message was delivered and only the acknowledgement failed. The CHO's followup calls already return the CoS's answer in the same result, with no error. The string appears in the tool result only, not in the gateway log, so a log count cannot show it (P-35 stays closed, APR-0068).
Meaning:
- CHO rule, appended to cho/AGENTS.md: "Handoff call (APR-0075, instruction set v1.7): to ask the CoS for a calendar change, call sessions_send with exactly these fields: sessionKey agent:cos:main, message (the whole task: what to do, dates and times, run ID, event ID), mode followup, timeoutSeconds 120. Never set watch. Never use mode notify or resume. Do not look up the tool's API files or list sessions first. The returned reply is the result. If a call fails or returns queued, resend the same message once with the same fields."
- CoS rule, appended to cos/AGENTS.md: "Reply by answering (APR-0075, instruction set v1.7): when the CHO's message asks for a calendar change, your answer to that message is the report to the CHO, with the run ID, the event ID and the two journal lines. Never call sessions_send to the CHO. If a send returns sentBeforeError true, it was delivered: do not send again."
- Apply with deploy/loop1/loop1-v17-upgrade.sh (gateway stopped; AGENTS.md of cho and cos only; run it with --dry-run first). No config change.
- Check: two Loop 2 scenario runs (P-38), read with scripts/verify/check_sessions_send.py.
- If the CoS still sends to the CHO after v1.7, the next step is a config rule (agents.entries.cos.tools.agentToAgent.send limited to coo). That needs its own APR entry; it is not decided here.
Closes: none (P-38 tracks the check)
Changeable: yes. A change is a new APR entry.
Applies to: the CHO and CoS instructions (v1.7); deploy/loop1/loop1-v17-upgrade.sh; scripts/verify/check_sessions_send.py; tests/scenario/bad-sleep-reschedule.md; deploy/loop1/STATE.md; P-38

## APR-0076 - Instruction set v1.7 verified in two Loop 2 runs; P-38 closed
Status: approved
Decided by: CEO
Your answer: "If the transcript is clean, a yes!" (2026-10-26, about run loop2-scn-004; Claude judged the transcript clean against the criteria below)
Evidence: v1.7 was applied on the VM at 01:43 AST on 2026-10-26 (loop1-v17-upgrade.sh; health check 43 PASS afterwards). Runs loop2-scn-003 (01:55 AST) and loop2-scn-004 (02:00 AST), both from Slack with the post starting with @COO:
- Checker (scripts/verify/check_sessions_send.py): all checks passed in both runs. Each run had exactly one CHO sessions_send to the CoS (mode followup, timeoutSeconds 120, no watch, status ok); the CoS sent nothing to the CHO; no SESSION_WORK_START_CHANGED in any result. Under v1.6, runs 001 and 002 had 5 and 4 CHO calls and 1 and 3 errors.
- Journal numstat 2 0 in both runs; the CHO logged -cho-01 (sleep) and -cho-02 (move).
- The COO reply named the CHO and the CoS with the event IDs in both runs; one line in the CoS channel; two lines in the CHO channel (one per event, as in runs 001, 015 and 016); no late reply; no FAILURE note.
Meaning:
- Instruction set v1.7 (APR-0075) stays as applied. P-38 is closed.
- The config option named in APR-0075 (remove cho from the CoS send list) is not needed. It stays available if a later run shows the CoS sending to the CHO again.
- Reopen P-38 (new APR entry needed) if the checker fails in a later run: the CHO sets mode notify or resume or watch, or the CoS sends to the CHO.
- The checker found the run by its run ID from this entry on (fix-68); the first version also counted the previous run's call from the same export.
Closes: P-38
Changeable: yes. A change is a new APR entry.
Applies to: the CHO and CoS instructions (v1.7); tests/scenario/bad-sleep-reschedule.md; deploy/loop1/STATE.md; scripts/verify/check_sessions_send.py

## APR-0077 - P-28: the Loop 2 calendar status set and the push job, as proposed
Status: approved
Decided by: CEO
Your answer: "P-28 is yes on the proposed" (2026-10-26). "The proposed" is the P-28 text in decisions/PENDING.md as it stood on 2026-10-26, summarised below. The sandbox draft research/sandbox/2026-10-25-agy/P-28-calendar-sync.md is a draft; this entry does not approve its details.
Meaning:
- Status set for the Loop 2 journal: requested, written, pushed, failed (with an attempt count and the last error), conflict, moved and delete-pending-approval, plus the Google event ID once pushed. Each change of status is a new line; the journal stays append-only (APR-0054, APR-0057), with the 14-day active window (APR-0072).
- Push job: a scheduled job in code, not the model (ADR-0008, ADR-0011), retries pending entries every 5 minutes (S-06, APR-0043). Before a retry it searches Google for the entry's unique name (APR-0034), so a write that succeeded but looked failed is not repeated.
- After 5 failures the COO is told and the CEO checks (S-06).
- If the Google token is revoked, all writes pause and an alert is posted (S-07, APR-0043).
- Unchanged: Google stays the calendar of record and the journal is the hold and audit trail (APR-0031); only title, start and end go to Google (APR-0032); moves and deletes by event ID use scripts/gcal/ (APR-0074); every delete needs the CEO's approval (APR-0044).
Not decided here (stays in P-28):
- Who posts the token-revoked alert while the CIO does not exist (Loop 2 has four agents).
- The status of an approved delete (the sandbox draft suggests "deleted"; it is not in the approved set).
- How a high-privacy event shows as busy together with the mandated title (APR-0032).
- What starts the job on the VM (the OpenClaw cron stays off).
- Which tool the job uses to create events (APR-0074 left it to this step), and the journal line format for the new statuses.
Closes: none (P-28 stays open until the job is built and tested)
Changeable: yes. A change is a new APR entry.
Applies to: P-28; the CoS calendar journal in Loop 2; scripts/gcal/ (the future push job); decisions/PENDING.md

## APR-0078 - P-28: answers to the four open points, and the push job built
Status: approved
Decided by: CEO
Your answer: asked with four choices on 2026-10-26; you picked "COO channel (Recommended)", "deleted (Recommended)", "Later, before real data (Recommended)" and "Plain cron under ubuntu (Recommended)".
Meaning:
- Alert target (point 1): the push job posts its alerts in the COO channel while the CIO does not exist. The channel ID is kept outside the repo (an environment setting on the VM). Every alert is also written to alerts.log in the job's state folder.
- Status of an approved delete (point 2): the status is "deleted". It joins the Loop 2 status set from APR-0077. The job runs a delete only after a delete-pending-approval line for the same event ID (APR-0044).
- High-privacy busy (point 3): deferred. It is decided before real data comes in, not now (APR-0073: Loop 2 runs on synthetic data).
- What starts the job (point 4): plain cron under ubuntu on the VM, every 5 minutes. The OpenClaw cron stays off. The CEO adds the cron line himself after a manual dry run and an alert test.
Build choices made by Claude, inside these answers (a change is a new APR entry):
- The job creates events with scripts/gcal/gcal_common.py (create_event, move_event, delete_event), so every rule of APR-0074 applies.
- Journal lines the job writes: same 7 columns plus a detail column, requested by "sync": pushed (google=<id>), failed (attempt=N; error=...), conflict (reason=...). A conflict is not retried.
- Deletes only run when the job is started with --allow-deletes. The default is off. The CEO turns it on later.
- A revoked login writes a pause file, sends one alert and stops all writes until the CEO logs in again and removes the file (S-07).
Closes: none (P-28 stays open until the job has run on the VM)
Changeable: yes. A change is a new APR entry.
Applies to: P-28; scripts/gcal/gcal_sync.py; scripts/gcal/gcal_sync_cron.sh; guides/calendar-sync-job.md; the CoS calendar journal in Loop 2

## APR-0079 - P-28: high-privacy events show as busy, built and tested now with fake data
Status: approved
Decided by: CEO
Your answer: "yes, item 1 and 2 is a go, but also include the high-privacy test with fake data to see it shown as busy in the test calendar, we dont need real data again for testing." (2026-10-26)
Meaning:
- Point 3 of P-28, deferred by APR-0078, is brought forward: it is built and tested now, on the test calendar, with fake data. The outcome is the one APR-0032 already decided: a high-privacy event appears in Google as "busy".
- Items 1 and 2 (five failed attempts, revoked login) are tested on the VM with throwaway state folders and a broken copy of the login file. Results: guides/calendar-sync-job.md.
Build choices made by Claude inside APR-0032 (a change is a new APR entry):
- A journal line is high privacy when its detail column holds privacy=high. The mark is remembered through the job's pushed line, and it follows a move: if the old name was high privacy, the new name is too, even if the new line has no mark.
- Google gets the title "busy", the start, the end, and the setting that shows the time as busy. The mandated title never goes to Google for these events.
- One extra field is stored in Google for these events: a hidden key that holds the journal's event ID (for example r1-cho-01). It holds no personal data. It is how the job finds the event again, because the title no longer identifies it. This is one field beyond title, start and end (APR-0032). You can say no to it.
- Moves and deletes of these events go by the Google event ID written in the journal's pushed line, and only touch an event that is titled busy and carries the hidden key. A delete still needs the delete-pending-approval line and --allow-deletes (APR-0044).
- The CoS does not write privacy=high today. Making it write the mark is an agent instruction change and needs a new yes from you. Until then nothing in Loop 2 is marked, and Loop 2 stays on synthetic data (APR-0073). Who decides that an entry is high privacy (the privacy gate, ADR-0003) and how that reaches the CoS must be decided before real data.
Closes: none (P-28 stays open until the high-privacy test has run on the VM)
Changeable: yes. A change is a new APR entry.
Applies to: P-28; scripts/gcal/gcal_busy.py; scripts/gcal/gcal_sync.py; guides/calendar-sync-job.md; contracts/policy/calendar.yaml (high_privacy_title)

## APR-0080 - P-28 closed: the calendar push job is built and tested
Status: approved
Decided by: CEO
Your answer: "close p28" (2026-10-26)
Evidence (2026-10-26, VM, Google test calendar, fake data; guides/calendar-sync-job.md has the commands and results):
- Unit tests: 137 pass on the repo, 116 of them on the VM.
- Push job by hand: dry run wrote nothing; create; second run with no change; move in place with a new title; conflict (same title at another time) left Google unchanged; delete gate refused without the delete-pending-approval line and without --allow-deletes, and ran with both (APR-0044).
- Failures: five failed attempts counted, the fifth marked final, one alert, no sixth try. A revoked login (broken copy of the login file) paused all writes, sent one alert and nothing was written.
- Alerts reached the COO channel once the gateway (terminal T1) was running. They need the gateway; otherwise they go to alerts.log only.
- High-privacy events (APR-0079): created as busy with a hidden key, the mandated title never in Google, moved and deleted by the same path.
- Cron (APR-0078): plain cron under ubuntu, every 5 minutes, installed 2026-10-26 13:31 AST on the test calendar. Scenario run loop2-scn-005 with the cron live: the CoS's move was pushed as a move of the same Google event.
Meaning:
- P-28 is closed. The job, the cron wrapper, the tests and the guide stay as built (APR-0077, APR-0078, APR-0079).
- Not part of this closure, moved to a new item P-40: the CoS writing the privacy mark and the privacy gate, switching the cron from the test calendar to the real calendar, the monthly journal archive job (APR-0072), and a look at the busy block in the Google Calendar app. All of it is needed before real data.
- Not part of this closure either: P-39 (the CHO did not write the health plan in run 005). It is a scenario finding, not a calendar one.
Closes: P-28
Changeable: yes. A change is a new APR entry.
Applies to: scripts/gcal/gcal_sync.py; scripts/gcal/gcal_busy.py; scripts/gcal/gcal_sync_cron.sh; guides/calendar-sync-job.md; decisions/PENDING.md

## APR-0081 - P-39: option A, instruction set v1.8 for the CHO
Status: approved
Decided by: CEO
Your answer: "lets go with A as recommended." (2026-10-26, after the root cause in P-39: the COO's wording differed between runs 005 and 006, and the setup note does not say what a change is)
Meaning:
- Option A of P-39: the health plan holds health facts and plan changes; calendar moves stay in the CoS journal.
- One rule is added to the CHO's AGENTS.md (instruction set v1.8), by deploy/loop1/loop1-v18-upgrade.sh (gateway stopped, AGENTS.md only, CHO only), in these words:
  - Health facts (APR-0081, instruction set v1.8): when a message reports a health fact (sleep, weight, a symptom), append a line to state/health-plan.md with the run ID and its own event ID, even if the message also asks for something else.
- Criterion 2 of the scenario (tests/scenario/bad-sleep-reschedule.md) becomes: the CHO logs the sleep fact in state/health-plan.md with its own event ID. It no longer asks for a line for the calendar move.
- The COO, the CoS and the CFO are not changed. The calendar path is not changed.
- Verification: two scenario runs in a row, each with the sleep line in the health plan (own event ID), the checker passing (APR-0075) and no deletions in the journal numstat. P-39 closes after that, with a new APR entry. If a run fails, P-39 stays open.
Closes: none (P-39 stays open until the two runs)
Changeable: yes. A change is a new APR entry.
Applies to: the CHO instructions (v1.8); deploy/loop1/loop1-v18-upgrade.sh; tests/scenario/bad-sleep-reschedule.md; decisions/PENDING.md (P-39)

## APR-0082 - P-39 closed: instruction set v1.8 verified by two passing runs
Status: approved
Decided by: CEO
Your answer: "yes close p39" (2026-10-26)
Evidence (2026-10-26, VM, Slack, calendar cron live on the Google test calendar, fake data):
- v1.8 (APR-0081) was applied on the VM at 17:17 AST (commit d26a5e8 in the CHO workspace, AGENTS.md only).
- loop2-scn-007 and loop2-scn-008, in a row, each passed: the CHO wrote the sleep fact (cho-01) in state/health-plan.md with its own event ID, and the move (cho-02) as well; the checker passed all checks (one CHO call to the CoS, followup, ok; no CoS send; no SESSION_WORK_START_CHANGED); the COO reply named the CHO and the CoS with both event IDs; numstat 5 0 then 6 0 (no deletions); the job moved the Google event in place.
Meaning:
- P-39 is closed. The CHO rule of APR-0081 stays as applied.
- The scenario passes with criterion 2 as reworded in APR-0081.
Closes: P-39
Changeable: yes. A change is a new APR entry.
Applies to: the CHO instructions (v1.8); tests/scenario/bad-sleep-reschedule.md; decisions/PENDING.md

## APR-0083 - P-31 closed for Loop 2: cost kill and alert
Status: approved
Decided by: CEO
Your answer: "It treats 5USD per day as a kill;  an alert at 1 USD per day. this is already done and verify so close it foor lop 2" (2026-10-26)
Meaning:
- Cost control for Loop 2: 5 USD per day is a kill, 1 USD per day is an alert. The CEO states this is done and verified; the repo holds no run record of it, so this entry rests on the CEO's statement.
- The enforced 5 USD monthly project limit (CEO 2026-10-23) and the per-run ceiling of APR-0056 are not changed.
- This replaces the earlier "can wait" (SD-002, 2026-10-25) and the deferral in APR-0073 for cost limits.
- P-31 is closed for Loop 2. Anything for later loops is a new item.
Closes: P-31
Changeable: yes. A change is a new APR entry.
Applies to: decisions/PENDING.md (P-31); OpenAI project settings

## APR-0084 - P-37 closed for Loop 2: COO SQLite maintenance warning
Status: approved
Decided by: CEO
Your answer: "yes on closing P-31, P-37 and P-32 (with the narrow version);" (2026-10-26)
Evidence: on the gateway logs of the Loop 2 runs loop2-scn-001 to -008 (2026-10-25 and 2026-10-26): one 'SQLite session write failed' on the COO (2026-10-26 01:55:50 AST, at the post of run 003), none in the other seven runs, and 0 'maintenance paused' lines (OpenClaw's 3-rejection limit was never reached). No visible effect in any run.
Meaning:
- P-37 is closed for Loop 2. The earlier condition (keep it open until checked on real Loop 2 runs) is met.
- Reopen if a 'maintenance paused' line appears in a gateway log, or if a run shows a visible effect of the warning.
Closes: P-37
Changeable: yes. A change is a new APR entry.
Applies to: decisions/PENDING.md (P-37)

## APR-0085 - P-32 closed for Loop 2: memory is the state files
Status: approved
Decided by: CEO
Your answer: "yes on closing P-31, P-37 and P-32 (with the narrow version);" (2026-10-26)
Meaning:
- Memory search (memory-core) and dreaming stay off through Loop 2 (APR-0061 stands).
- Agent memory for Loop 2 is the state files: the calendar journal, the health plan and the other state files. Loop 2 runs 001 to 008 worked on this basis.
- ADR-0011 is written (append-only history, projected state) from what is built.
- Not decided and moved to a new item P-41: local embeddings (SD-005), checking state files before answering (SD-006), short COO handoffs (SD-007), and how much context the COO builds up.
Closes: P-32
Changeable: yes. A change is a new APR entry.
Applies to: decisions/adr/ADR-0011-append-only-history-projected-state.md; decisions/PENDING.md (P-32, P-41)

## APR-0086 - Privacy mark: the chief marks it; health and finance default to high (P-40 item 1)
Status: approved
Decided by: CEO
Your answer: "yes on "chief marks it, health and finance default to high"" (2026-10-26)
Meaning:
- The CoS does not decide privacy. When it writes a journal line it writes privacy=high in the detail column if (a) the requesting chief marks the entry high privacy, or (b) the requesting chief owns health or finance (the CHO or the CFO), which is high by default. The push job then shows the entry as busy in Google (APR-0079).
- The CEO can ask for any entry to be private in a request; the CoS then writes the mark.
- Lowering a default (showing a health or finance entry in full) is not allowed until the CEO decides it in a new entry.
- This changes the CoS and the CHO/CFO instructions (instruction set v1.9). It is built as a script and tested on fake data before it is applied. Nothing changes on the VM with this entry.
- Verification: a scenario run on fake health data in which the Google test calendar shows the entry as busy, the mandated title is not in Google, and the journal numstat has no deletions.
Closes: none (P-40 stays open for the real calendar and the archive job)
Changeable: yes. A change is a new APR entry.
Applies to: the CoS, CHO and CFO instructions (v1.9); decisions/PENDING.md (P-40)

## APR-0087 - Busy block seen in the Google Calendar app (P-40 item 4)
Status: approved
Decided by: CEO
Your answer: "i checke earlier and the calendar showed busy, so we can close this aswell" (2026-10-26)
Meaning:
- The CEO looked at the test calendar in the Google Calendar app earlier and the high-privacy event showed as busy. P-40 item 4 is done.
Closes: none (item of P-40)
Changeable: yes. A change is a new APR entry.
Applies to: decisions/PENDING.md (P-40)

## APR-0088 - Instruction set v1.9 and the job change for privacy (carries out APR-0086)
Status: approved
Decided by: CEO
Your answer: "yes on 'chief marks it, health and finance default to high'" (APR-0086, 2026-10-26); this entry records what was built from it
Meaning:
- Built, not yet applied on the VM: deploy/loop1/loop1-v19-upgrade.sh (CHO, CoS and CFO; AGENTS.md only; gateway stopped). Rules: the CHO and the CFO say privacy=high in every message to the CoS; the CoS writes privacy=high in the journal detail column for an entry the chief marked, for every CHO or CFO entry, or when the CEO asked, on the moved line and the new line; it never writes a lower privacy for an entry that was high.
- Needed by the rule, so built with it: the push job turns a normal Google event into a busy event when the entry is marked high later or a move carries the mark (`made busy`). Before this a move of a normal event into a high-privacy entry was a conflict. Busy to normal is still not supported.
- Added with it: gcal_delete.py --busy-key, so a leftover busy event can be deleted with the CEO's approval.
- Verification: the scenario run in tests/scenario/bad-sleep-reschedule.md ("Loop 2 privacy checks under v1.9"). If a run fails, nothing else changes.
Closes: none (P-40 stays open for the real calendar and the archive job)
Changeable: yes. A change is a new APR entry.
Applies to: scripts/gcal/gcal_busy.py; scripts/gcal/gcal_sync.py; scripts/gcal/gcal_delete.py; deploy/loop1/loop1-v19-upgrade.sh; the CHO, CoS and CFO instructions (v1.9); tests/scenario/bad-sleep-reschedule.md; guides/calendar-sync-job.md

## APR-0089 - Instruction set v1.9.1: the CoS never edits the journal header (Claude Code handover)
Status: approved
Decided by: CEO
Your answer: "i will install claudei the terminal, prepare a prompt to handover this loop to him, i will give me him ful autority based on your prompt then i will tell you what he did and found" (2026-10-26). The prompt allowed a smallest-change fix of an agent instruction on the condition that its text and reason are recorded here. Then: "here you go" (the report).
Evidence (2026-10-26, VM, Slack, fake data, test calendar; report in ops/handover-2026-10-26-claude-code-report.md):
- Run loop2-scn-009 (first under v1.9): everything passed except the journal numstat (6 1, then 7 1). Cause found by Claude Code in the CoS trajectory: the CoS edited the journal header line, adding "| detail" to "requested by", because the v1.9 rule describes an 8-column line and the header has 7. The seed lines and the job were not involved.
- Fix, applied on the VM by Claude Code with the gateway stopped: one rule appended to the CoS AGENTS.md (commit 78b71ff, "Loop 1 instructions v1.9.1 (journal append only)"):
  - Journal append only (instruction set v1.9.1): the header line "name | start | end | status | run ID | event ID | requested by" stays exactly as it is. The detail column is not added to it. Never edit, replace or delete an existing journal line, including the header. Only add new lines at the end of the file, and put privacy=high in the detail column of those new lines.
- Run loop2-scn-010 is void (a prep error: the CHO session compaction failed right after a gateway restart, so the CHO remembered run 009 and did not call the CoS; not an instruction fault).
- Runs loop2-scn-011 and loop2-scn-012, in a row, passed all criteria: numstat 5 0 then 6 0, checker all passed, both CoS lines carry privacy=high, header untouched, sleep line with its own event ID, COO summary names the CHO and the CoS with both event IDs, Google shows one busy event on 10-29 07:00 and no Workout title for 10-28 or 10-29. 0 'maintenance paused'; no 'SQLite session write failed' from the current gateway process.
Meaning:
- The v1.9.1 rule stays as applied. The verification asked in APR-0086 (a scenario run that shows busy in the test calendar) is met by runs 011 and 012. P-40 item 1 is done.
- Since this handover the gateway runs from Claude Code's shell in the background (log ~/loop1/gateway.log), not from terminal T1. The CEO decides when T1 owns it again (see deploy/loop1/STATE.md).
Closes: none (P-40 stays open for the real calendar and the archive job)
Changeable: yes. A change is a new APR entry.
Applies to: the CoS instructions (v1.9.1); deploy/loop1/loop1-v191-upgrade.sh; tests/scenario/bad-sleep-reschedule.md; decisions/PENDING.md (P-40); deploy/loop1/STATE.md

## APR-0090 - Next steps for Loop 2: 04:00 reset report, gateway keep-alive, real-calendar test, Loop 2 close record
Status: approved
Decided by: CEO
Your answer (2026-10-26, evening): "if part 1 need a red on the logs in the morning, why woundnlt'd we be able to see the resets fro other nights?? or if it reset we should be able to create a script that runs say at 5:00 to read it and maybe post it to slack for me to see it. have claude code do that on the prompt, also you should tell claude that the gateway need to keep running and i might close the laptop to sleep losing terminal and he should still be running it i the vm." / "2. ok let him do the test on the real calendar" (his primary Google calendar; the address is not written in the repo) / "3. do it" / "4. defer"
Meaning:
- P-36 (04:00 reset check): first look at the evidence of past nights (gateway logs, session stores) to see the resets. Then a read-only script runs at 05:00 AST by cron on the VM and posts a short report to Slack (the COO channel) and to a log file. The reset is lazy (applied at the first message after 04:00), so "no message yet, reset pending" is a normal result. The "not to be raised" request of 2026-10-25 is lifted.
- The gateway must keep running on the VM without a terminal. Claude Code runs and keeps it (detached; one process); the CEO may close his laptop.
- P-40 item 2: Claude Code does a test on the CEO's primary Google calendar with the existing job and test events only (create, move, make busy, delete by key), reads no personal event titles, and leaves the cron on the test calendar. Moving the cron to the real calendar is NOT approved by this entry; it stays a separate decision.
- P-40 item 3 (monthly journal archive job, APR-0072): deferred.
- Loop 2 close record drafted at deploy/loop2/LOOP2-CLOSE-RECORD.md. It is a draft; Loop 2 closes only on the CEO's sign-off in a new APR entry.
- The agents' instructions are not changed by this entry.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: decisions/PENDING.md (P-36, P-40); deploy/loop2/LOOP2-CLOSE-RECORD.md; deploy/loop1/STATE.md; the gateway and cron on the VM

## APR-0091 - Gateway as a systemd user service; 05:00 reset report cron (carries out APR-0090)
Status: approved
Decided by: CEO
Your answer: the words recorded in APR-0090 ("the gateway need to keep running and i might close the laptop to sleep losing terminal and he should still be running it i the vm"; "create a script that runs say at 5:00 to read it and maybe post it to slack for me to see it. have claude code do that on the prompt"). This entry records what Claude Code built from them; the CEO can refuse or change either part.
Evidence (2026-10-26 evening, VM; report in ops/handover-2026-10-26-claude-code-report-2.md, files in deploy/loop2/vm/):
- Gateway: user service openclaw-loop1-gateway (unit file deploy/loop2/vm/openclaw-loop1-gateway.service, installed at ~/.config/systemd/user/). Restart=always (5 s), starts at boot (linger on), log ~/loop1/gateway.log, secrets only through EnvironmentFile (never printed). A kill -9 of the main process was followed by an automatic restart with one process and Slack connected on all four accounts. Commands from any terminal on the VM: systemctl --user status|stop|start|restart openclaw-loop1-gateway. Stop it before changing any AGENTS.md; do not start a second gateway by hand. Stopping can take up to 330 s (graceful drain). Terminal T1 is no longer needed.
- 05:00 report: cron line 0 5 * * * bash $HOME/loop1/daily-reset-report.sh >> $HOME/loop1/reset-check/cron.out 2>&1 (AST). The script (daily-reset-report.py) is read-only on the agents' databases, never messages an agent, saves an append-only snapshot, appends to ~/loop1/reset-check/report.log and posts to the COO channel. One real run at 20:05 AST posted. A result of "no message since 04:00, reset pending" is normal (the reset is lazy).
- P-36 history (read-only on the databases): one daily reset confirmed (COO channel session, reason daily, 2026-10-24 18:41, the first message after 04:00). The reset is a marker inside the channel session, not a new session ID; main sessions got new IDs at the first activity after 04:00, but the prep compactions ran at the same times, so daily reset and compaction cannot be separated there. The CHO, CoS and CFO channel sessions show no readable marker; the 05:00 reports will settle it.
Meaning:
- The systemd service is the gateway's owner. Claude Code or the CEO may stop and start it with systemctl on the VM.
- The 05:00 report cron stays on. P-36 stays open until the reports have shown the resets of the CHO, CoS and CFO.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop2/vm/openclaw-loop1-gateway.service; deploy/loop2/vm/daily-reset-report.sh; deploy/loop2/vm/daily-reset-report.py; the gateway and cron on the VM; deploy/loop1/STATE.md; decisions/PENDING.md (P-36)

## APR-0092 - Delete gate, approval requests, CFO route, overlaps, confirmed reports (instruction set v1.10)
Status: approved
Decided by: CEO
Your answer: "yes to all, proceed" (2026-10-26, to the six proposals a to f below, after handover 3 showed the gaps; the CEO's own points: "the report should always be confirmed. nothing to assumptions"; on overlaps "COS should log this information and there should be an easy understanding for me to know what happend ... the system can't depend all the time on my to self heal"; on approvals "an agent tell me ... risk analysis and then i can say explain more or approved")
Evidence: handover 3 (ops/handover-2026-10-26-claude-code-report-3.md; tests/scenario/delete-approval.md, cfo-entry.md, overlap-conflict.md, privacy-request.md): runs loop2-scn-013 and -017 wrote deleted at once with no delete-pending-approval line, the COO said the CEO had approved when he had only asked, and reported Google as deleted when nothing changed (the job's guard held); in 015 the CFO could not message the CoS, so the COO relayed; in 016 the CoS refused an overlap and logged nothing.
Meaning:
- a) Deletes (refines APR-0044): the CEO's own clear instruction to delete a named entry is his approval: the CoS appends delete-pending-approval and deleted (same event ID). A delete a chief asks for, or a delete the CEO only asks about, gets only the pending line and the COO asks the CEO. Moves are not deletes (APR-0057).
- b) Deletes reach Google through the 5-minute job only when GCAL_ALLOW_DELETES=1 is set in ~/loop1/gcal-sync/env, and only after the delete gate passes its re-runs. The job still deletes only a LifeOS-titled event with a pending line and a deleted line for the same event ID; personal events are never touched.
- c) Approval requests: anything that needs the CEO's yes is asked in one standard message: What. Used for. Why now. Risk if approved. Risk if not. Recommendation. Reply: approve, explain more, or keep. It applies to every agent that asks the CEO (the COO today; the CIO for system changes later).
- d) The CFO sends its calendar entries straight to the CoS (as APR-0044 intends; the CoS relieves the COO), with the CHO's handoff call and its own event IDs. Its OpenClaw send list must include the CoS (a VM config change).
- e) Overlaps (S-08): the existing entry keeps its slot; the CoS appends a conflict line (reason=overlaps <entry>), offers the nearest free slot, writes the entry when the requester accepts, and the COO sends the CEO a one-line notice (no action needed unless he overrides). Only when the time cannot move does the CEO decide. Which domain wins a hard clash is not decided here.
- f) The COO reports only what the CHO, CFO or CoS confirmed, names who confirmed it, says "not confirmed" otherwise, never says Google changed and never makes up an event ID.
- The exact rule text is in deploy/loop1/loop1-v110-upgrade.sh (CoS: deletes, overlaps; COO: confirmed reports, approval requests and notices; CFO: handoff call). Built and unit-tested; not applied on the VM by this entry's fix script.
- Verification (P-42): scenario re-runs of delete (CEO instruction, CEO question, chief request), CFO entry, overlap, and the bad-sleep regression; then GCAL_ALLOW_DELETES=1 and one approved delete that reaches the test calendar.
Closes: none (P-42 opened)
Changeable: yes. A change is a new APR entry.
Applies to: the CoS, COO and CFO instructions (v1.10); deploy/loop1/loop1-v110-upgrade.sh; scripts/gcal/gcal_sync_cron.sh; the CFO send list in the OpenClaw config on the VM; tests/scenario/*.md; decisions/PENDING.md (P-42)

## APR-0093 - Delete order, delete-line event IDs, approval layout, delete flag (instruction set v1.10.1)
Status: approved
Decided by: CEO
Your answer: "yes, proceed" (2026-10-26 23:30, to the four proposals below, after Claude Code's handover 4 and the assistant's verification message)
Evidence: handover 4 (ops/handover-2026-10-26-claude-code-report-4.md; tests/scenario/delete-approval.md): run loop2-scn-018 failed (the CoS wrote only the deleted line, after the COO wrote that the CEO's exact words approved the deletion); 019 wrote the entry title as the event ID on the delete lines and 025 an ID the COO made up; the seven-item approval request (020) came out on one line. Runs 019, 020, 021 and 025 passed; the job's guard held in every run.
Meaning:
- 1) GCAL_ALLOW_DELETES=1 stays ON in ~/loop1/gcal-sync/env while the cron pushes only to the test calendar. The cron is not moved to the real calendar until the delete gate passes repeatedly (at least three D1 runs in a row after v1.10.1).
- 2) The CoS always appends delete-pending-approval first, even when the message says the CEO approved; deleted comes second and only on the CEO's own quoted words. The COO never writes approving or approved unless the CEO's words say so.
- 3) Both delete lines carry the event ID of the entry's existing journal line (for example seed-3), never the title and never an ID the COO makes up. If the CoS cannot find the entry it writes nothing and says so.
- 4) Each item of the seven-item approval request is printed on its own line.
- The exact rule text is in deploy/loop1/loop1-v1101-upgrade.sh (CoS: delete order and event ID; COO: delete requests and approval layout). Built and unit-tested; not applied on the VM by this entry's fix script.
- Verification (P-42): the D1 delete scenario run at least three times in a row with new run IDs, each with pending then deleted lines, the entry's event ID, and the COO reply true; D2 once more; the regression bad-sleep-reschedule once.
Closes: none (P-42 stays open until the re-runs pass)
Changeable: yes. A change is a new APR entry.
Applies to: the CoS and COO instructions (v1.10.1); deploy/loop1/loop1-v1101-upgrade.sh; the delete flag in the VM cron environment; the move of the cron to the real calendar (waits); tests/scenario/delete-approval.md; decisions/PENDING.md (P-42)

## APR-0094 - Delete lines carry no privacy mark or detail (instruction set v1.10.2)
Status: approved
Decided by: CEO
Your answer: "A" (2026-10-27 00:46, to the choice between A, a one-line CoS rule, and B, a job change that ignores the detail on delete lines)
Evidence: handover 5 (ops/handover-2026-10-27-claude-code-report-5.md; tests/scenario/delete-approval.md): in run loop2-scn-030 the CoS added privacy=high to both delete lines of a plain entry; the push job treated the entry as a busy event, found a plain Google event and wrote a conflict line, so the delete did not reach Google (the guard held, nothing was lost). Run 032 had no privacy mark and the delete went through.
Meaning:
- On a delete-pending-approval line and on a deleted line the CoS copies only the run ID, the event ID and requested by, and leaves the detail column empty.
- Option B (the job ignoring the detail on delete lines) is not chosen. Nothing in the job changes.
- The exact rule text is in deploy/loop1/loop1-v1102-upgrade.sh (CoS only). Built and unit-tested; not applied on the VM by this entry's fix script.
- Verification (P-42): D2 three runs in a row with new run IDs, each with only the pending line first, deleted second, no detail on either line, and the cron deleting the event; D1 once; the regression once.
- Not decided: whether the one failure in run 030 blocks the move of the cron to the real calendar. That stays with the CEO and waits for these re-runs.
Closes: none (P-42 stays open until the re-runs pass)
Changeable: yes. A change is a new APR entry.
Applies to: the CoS instructions (v1.10.2); deploy/loop1/loop1-v1102-upgrade.sh; tests/scenario/delete-approval.md; decisions/PENDING.md (P-42)

## APR-0095 - The COO answers a pending delete with the seven-item request every time (instruction set v1.10.3)
Status: approved
Decided by: CEO
Your answer: "approved" (2026-10-27 01:28, to the decision the assistant put to him: approve the COO rule that, when the CoS reports a delete-pending-approval line, the COO always posts the seven items, each on its own line)
Evidence: handover 6 (ops/handover-2026-10-27-claude-code-report-6.md; ops/scenario-results-2026-10-27/loop2-scn-035.txt): in run 035 the COO answered a delete question in plain sentences and skipped the seven-item request; the lines and the job were right. Runs 033, 034, 037 and 038 printed all seven items. D2 stood at 4 of 5.
Meaning:
- When the CoS reports a delete-pending-approval line, the COO always posts the seven items (What, Used for, Why now, Risk if approved, Risk if not, Recommendation, Reply), each on its own line. A plain sentence is not enough, and a delete question is never answered in prose only.
- Nothing else changes: the CoS rules, the job and the delete flag stay as they are.
- The exact rule text is in deploy/loop1/loop1-v1103-upgrade.sh (COO only). Built and unit-tested; not applied on the VM by this entry's fix script.
- Verification (P-42): D2 three runs in a row with new run IDs, each with the seven items on their own lines and the delete lines as before; then D1 once and the regression once.
- Not decided: whether the cron moves to the real calendar. That stays with the CEO and waits for the D2 re-runs and the first 05:00 report.
Closes: none (P-42 stays open until the re-runs pass)
Changeable: yes. A change is a new APR entry.
Applies to: the COO instructions (v1.10.3); deploy/loop1/loop1-v1103-upgrade.sh; tests/scenario/delete-approval.md; decisions/PENDING.md (P-42)

## APR-0096 - Loop 2 signed off; APR-0073 ends; no move to the real calendar
Status: approved
Decided by: CEO
Your answer: "approve for loop 2 sign-off" (2026-10-27 09:12, to the assistant's proposal after the first 05:00 report). Earlier the same day: "close after we see the 05:00 report" (for P-42), and on the real calendar: "a calendar yes on stays on test calendar. a test is. a calendar what works there, also works on the real, we can close this idea of real calendar".
Evidence: deploy/loop2/LOOP2-CLOSE-RECORD.md (now signed); the delete gate passed (D1 in runs 027 to 029, 036 and 044; D2 in runs 041 to 043; regression 031, 039, 045; ops/handover-2026-10-27-claude-code-report-7.md); health check 54 PASS, 0 WARN, 0 FAIL; the 05:00 report ran on 2026-10-27, posted to the COO channel (exit 0) and compared the session IDs with the snapshot, showing "reset pending (normal)" because no agent had a message after 04:00 (ops/ and the report log on the VM).
Meaning:
- Loop 2 is closed. The close record is signed by this entry.
- APR-0073 (cloud-only, synthetic data, time-boxed) ends today. Any new work needs its own APR; a Loop 3 APR is required before real data or a local model.
- This entry stops nothing on the VM. The gateway, the four agents, the 5-minute cron on the Google TEST calendar (GCAL_ALLOW_DELETES=1) and the 05:00 report keep running as they are, on synthetic data only, until the CEO records a Loop 3 APR or says to stop. No real data enters them. This continuation exists so the P-36 watch below can finish. A change is a new APR.
- P-42 is closed (the delete gate, instruction sets v1.10 to v1.10.3, APR-0092 to APR-0095).
- P-40 item 2 is closed: the cron is not moved to the real calendar. What works on the test calendar works on the real one (the real-calendar test of 2026-10-26 passed); the idea is dropped, not scheduled.
- P-36 stays open as a watch item, not closed: the 05:00 report job works end to end, but no reset has been seen yet on the CHO, CoS and CFO channel sessions, and the new COO and CFO main session IDs seen on 2026-10-26 at 20:44 to 20:47 have an unknown cause (not tested).
- Deferred and carried on: the monthly journal archive job (about 1,000 lines), P-41 memory beyond the state files, P-26 Slack files:read, P-09 spikes, P-17 dashboard.
- Loop 3 is not defined by this entry.
Closes: P-42; P-40 item 2; Loop 2; APR-0073 (ends)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop2/LOOP2-CLOSE-RECORD.md; decisions/PENDING.md (P-36, P-40, P-42); deploy/loop1/STATE.md; the Loop 2 setup on the VM

## APR-0097 - Loop 3 scope: rebuildable repo, structure test, privacy gate and security before real data
Status: approved
Decided by: CEO
Your answer: "ok, i approve you loop 3 scope. proceed so cclod cn start working" (2026-10-27 20:57, to the assistant's revised Loop 3 scope after five external reviews; on the structure test he asked "what changes in our design if i approve?" and was told: nothing until a separate decision on the results)
Evidence: the external reviews and their verification (2026-10-27, in the planning chat): src/lifeos/router/gate.py is empty; agent-files/ is empty while the live instructions exist only on the VM (baseline plus 13 appended rule sets); the security documents (research/threat-model.md, ops/risk-register.md, ops/incident/kill-switch.md, ops/incident/p1-response.md, ops/recovery/host-loss.md, ops/recovery/restore-drill.md, ops/openclaw-update-policy.md, ops/success-metrics.md) and scripts/ops/kill-switch.sh are empty; most Loop 2 failures came from hand-offs between agents (tests/scenario/bad-sleep-reschedule.md run log); the code guard of the push job held when the agents skipped the delete gate (runs 013, 017, 018).
Meaning:
- Loop 3 runs in this order:
  1. Rebuildable repo: the live agent files of the COO, CHO, CoS and CFO are mirrored unchanged into agent-files/; a check compares the VM with the repo; a one-command regression suite runs all Loop 2 scenarios with measured cost.
  2. Structure test: the same suite run with one agent holding the four domains' rules behind the same code guards; compare pass rate, tokens, cost and prompt size. It does not change the running agents. Any change of structure is a separate CEO decision with its own APR.
  3. Privacy gate in code (ADR-0003): privacy follows the data's source domain (health and finance high, APR-0086); a model may raise the level, never lower it; tests for S-04.
  4. Security minimum: threat model, OpenClaw update and patch policy, a kill switch in code, a restore drill; decisions on agent isolation (APR-0070 deferred Docker) and on the public repo (ADR-0015).
  5. Identity-access contract (contracts/identity-access.yaml, ADR-0016).
  6. Success metrics and one real data feed (health), the local-model hardware decision, then real data behind the gate only after a separate CEO yes.
- Consolidating each chief's instructions into one clean file waits for the result of step 2.
- Until step 6 is approved, the VM setup stays on synthetic data, the cloud model and the Google test calendar, as APR-0096 left it. No new exception is granted here.
- Brought to the CEO later as separate questions: the rule for when a chief is its own agent (data scope, privacy tier, autonomy), tiered approvals once the regression suite exists, the public repo.
Closes: none (P-43 opened)
Changeable: yes. A change is a new APR entry.
Applies to: agent-files/; deploy/loop1/health-check.py; the regression suite (deploy/loop3/); src/lifeos/router/gate.py; the security documents listed above; contracts/identity-access.yaml; decisions/PENDING.md (P-43)

## APR-0098 - Slack channel IDs stay out of the repo: placeholders in the agent-files copies
Status: approved
Decided by: CEO
Your answer: "approved." (2026-10-27 22:06, to the proposal that the repo copies of the CoS, CHO and CFO AGENTS.md hold a placeholder instead of the Slack channel ID, and the parity check fills in the real ID from the VM-only slack-channels.env before comparing)
Evidence: ops/handover-2026-10-27-claude-code-report-8.md: the live cos, cho and cfo AGENTS.md each hold one channel ID (written by loop1-v13-upgrade.sh from ~/loop1/slack-channels.env), so they were not copied; the repo scripts rebuild all 16 live files byte for byte with that env file. A rebuild with placeholder IDs gives files whose sizes differ from the live ones by exactly 7 bytes each (the placeholder is 18 characters, a Slack ID is 11).
Meaning:
- agent-files/executive/cos/AGENTS.md, agent-files/department/cho/AGENTS.md and agent-files/department/cfo/AGENTS.md hold {{COS_CHANNEL_ID}}, {{CHO_CHANNEL_ID}} and {{CFO_CHANNEL_ID}} where the live files hold the real ID. They are produced by the repo scripts from a placeholder env file. No real ID enters the repo (STATE.md "Never" stays in force).
- The health check replaces each placeholder with the real value from ~/loop1/slack-channels.env (keys staff-cos, health-cho, finance-cfo) and compares sha256 with the live file. If the env file or a key is missing, the check is WARN, not PASS.
- tests/unit/test_agent_files_rebuild.py rebuilds all 16 files from the repo scripts in a temporary home and checks each against agent-files/. A script change that does not reach agent-files/ (or the reverse) fails the unit tests.
- No agent behaviour changes. No VM change by this entry's fix script; Claude Code installs the updated health check (handover 9).
Closes: none (P-43 step 1 point)
Changeable: yes. A change is a new APR entry.
Applies to: agent-files/; deploy/loop1/health-check.py; tests/unit/test_agent_files_rebuild.py; decisions/PENDING.md (P-43)

## APR-0099 - Structure test: counted comparison of one agent against the four-agent set
Status: approved
Decided by: CEO
Your answer: "so we are still no deviating from our architeture multiagent design, we are just doing a single agent test, right? if so, then i approved to test. multiagent still holds since the entire architecture is disign like this, but testing a new a pproach is always welcoming. fix99 is in place, proceed, i approved." (2026-10-27 23:23, after the answer that the four-agent design is unchanged and the solo agent is a test-only copy)
Evidence: ops/handover-2026-10-27-claude-code-report-9.md; deploy/loop3/structure-test/design.md; baseline runs ops/regression/loop3-reg-001 to -003; decisions/PENDING.md P-43 step 2.
Meaning:
- The four-agent architecture (COO, CHO, CoS, CFO) stays the design and stays running, unchanged. The solo agent is a test-only copy on synthetic data and the Google test calendar. No decision about the structure is taken here; any change of structure is a separate CEO decision with its own APR.
- P-35 treatment (tooling only): a sessions_send acknowledgement error is reported as informational ("ack error seen") and does not fail a run; the runner runs the job when the journal checks pass. A missing or duplicate write stays a failure. The three baseline runs are re-scored with both rules side by side.
- Design adjustments: the solo agent uses one persistent main session compacted like the other agents; the counted comparison is six runs per scenario per variant (the three baseline runs plus three new four-agent suites, and six solo runs per scenario, about 63 runs, about 0.30 USD); criteria that exist only for hand-offs are reported separately as "4-set only".
- The test measures reliability, not data-scope isolation (ADR-0016, APR-0086); it cannot alone justify merging agents.
- The two four-agent gaps (D2 "requested by COO", overlap slot not offered) are held until the comparison is done so the baseline stays stable.
- Go for handover 10 (deploy/loop3/handover-10-claude-code-vm.md), outside 02:30 to 05:10 AST. Cost limits as before: under 0.05 USD per run, under 1 USD per night.
Closes: none (P-43 step 2 continues)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop3/structure-test/; deploy/loop3/vm/regression-suite.sh and reg-criteria.py; decisions/PENDING.md (P-43)
## APR-0100 - Delete gate in code and in instructions (option C)
Status: approved
Decided by: CEO
Your answer: "c is approved, fix 101 is done" (2026-10-28 18:22, to the proposal: A an instruction rule that only the CEO's own message counts as approval, B a code check in the push job that refuses a delete without proof of a CEO approval, C both with the code check first)
Evidence: ops/structure-test/comparison/loop3-cmp-001/loop3-cmp-001-04.txt and loop3-cmp-003/loop3-cmp-003-04.txt (a delete asked for by the CHO ended as a deleted line and a deleted Google event with no CEO message; in 003-04 the COO told the CoS it relayed the CEO's approval); comparison.md; APR-0044, APR-0093.
Meaning:
- Code first: the push job gets a check that runs a deleted line only when a ledger outside the agents' workspaces holds a CEO approval record for the same run and event. Built and tested switched off (handover 11); switched on only after the writer of the ledger exists and a regression run shows D1, D2 and D3 behave.
- Then the instruction rule (A): a deleted line requested by CEO only when the agent itself received the CEO's own message; a chief's request or a relayed approval gives a pending line only. The exact text is shown to the CEO before it goes live (new APR for the wording if it differs from this entry).
- Handover 11 first checks whether an agent-proof record can be made on this VM; if that needs a CEO decision, it stops and asks.
- No agent file, config, binding or cron changes in this entry. The four-agent design is unchanged. The D2 and overlap gaps stay held until this is settled.
Closes: none (P-43 continues; opens as P-44 below)
Changeable: yes. A change is a new APR entry.
Applies to: scripts/gcal/gcal_sync.py; the COO, CoS, CHO, CFO AGENTS.md (later); decisions/PENDING.md (P-44)
## APR-0101 - Delete gate: runner-written ledger first, then the gateway plugin
Status: approved
Decided by: CEO
Your answer: "C approve first then A" (2026-10-28 18:37, to the proposal: A a gateway plugin on the message_received hook writes the ledger; B a transcript reader; C a runner-written ledger for the regression scenarios only; recommendation C first, then A; "fix 103 in place")
Evidence: ops/handover-2026-10-28-claude-code-report-11.md (the inbound record exists outside the agent workspaces; senders are written by the gateway); the --require-ceo-ledger check in scripts/gcal/gcal_sync.py; ops/delete-gate/.
Meaning:
- Step C (handover 12): the scenario runner, which is code, writes a ledger line for each CEO message that asks for or approves a delete; the regression job step runs the push job with --require-ceo-ledger. The cron does not get the option. Three runs each of D1, D2, D3 and a by-hand forged-line test show the gate.
- Step A comes after C is read: a gateway plugin on message_received appending the CEO's Slack messages to a ledger outside the workspaces. It needs a gateway restart, the CEO's Slack user ID in a local file (never in the repo) and the CEO's separate yes on the plugin code before it is installed. That yes is a new APR.
- commands.ownerAllowFrom stays unset. The cron stays without the option until A is installed and tested.
- Rule A (instruction wording) is rewritten after A is designed, shown to the CEO, and recorded with its own APR.
- No agent file, config, binding or cron changes in this entry. The four-agent design is unchanged.
Closes: none (P-44 continues)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop3/vm/regression-suite.sh; scenario-run.sh; ~/loop1/ceo-ledger/ (VM); decisions/PENDING.md (P-44)
## APR-0102 - Delete gate step A: build and test the CEO ledger plugin (not installed)
Status: approved
Decided by: CEO
Your answer: "approved." (2026-10-28 20:17, to the proposal: build and test the gateway plugin code on the VM, but do not install it until the CEO has seen the code)
Evidence: ops/handover-2026-10-28-claude-code-report-12.md (the gate works in the regression runs: D1 and D2 deletes done with a ledger line, D3 deleted lines skipped by the job, the forged-line test refused); ops/handover-2026-10-28-claude-code-report-11.md (the message_received hook; the sender is written by the gateway).
Meaning:
- Handover 13 designs and writes the plugin (observe-only, fail closed, stores the hash and event-like tokens of the CEO's Slack messages, not the text) and the matching rule in the push job, with tests on fake payloads, plus an install test plan. Nothing is installed, no gateway restart, no config change, the cron stays without the option.
- Installing the plugin (one gateway restart, the CEO's Slack ID in ~/loop1/ceo-slack-id) needs the CEO's separate yes on the code and the test plan, as a new APR.
- Rule A (instruction wording) is rewritten after the install is decided and is recorded with its own APR.
- The four-agent design is unchanged. The D2 requested-by and overlap gaps stay held.
Closes: none (P-44 continues)
Changeable: yes. A change is a new APR entry.
Applies to: scripts/gcal/gcal_sync.py; a new plugin (VM, later); decisions/PENDING.md (P-44)
## APR-0103 - Delete gate step A: approve word and the event ID in the COO reply line
Status: approved
Decided by: CEO
Your answer: "approved you recommended options." (2026-10-28 21:23, to the two decisions: intent: (i) the plugin also records whether the message has the word approve with no negation and the job requires it; approvals without an event ID: (a) the COO's request line asks for "approve <event ID>"; "fix 107 is done")
Evidence: ops/handover-2026-10-28-claude-code-report-13.md and deploy/loop3/ceo-plugin/design.md section 4 (the matching rule cannot prove intent; an approval with no event ID does not count).
Meaning:
- Handover 14 adds the boolean approve_word to the plugin (true only with a whole-word approve and none of a conservative list of blocking words) and makes the job require it for Slack ledger entries. A false is safe: the CEO writes the message again.
- The COO reply line becomes "Reply: approve <event ID>, explain more, or keep". It is an instruction change: Claude Code only drafts the text (v1.10.4). The CEO approves the wording first, as a new APR. A bare "approve" will not delete.
- Nothing is installed. The install of the plugin (one gateway restart, the CEO's Slack ID typed by the CEO into ~/loop1/ceo-slack-id) is a separate yes and a new APR, after handover 14.
- The cron stays without the option. The four-agent design is unchanged; the D2 requested-by and overlap gaps stay held.
Closes: none (P-44 continues)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop3/ceo-plugin/; scripts/gcal/gcal_sync.py; the COO AGENTS.md (later, v1.10.4); decisions/PENDING.md (P-44)

## APR-0104 - The COO's delete reply line asks for "approve <event ID>" (instruction set v1.10.4)
Status: approved
Decided by: CEO
Your answer: "approve" (2026-10-28 22:06, to the exact wording in deploy/loop3/ceo-plugin/coo-reply-line-proposal.md: for deletes only, the last item "Reply: approve <event ID>, explain more, or keep"; one short sentence telling the CEO to type approve and the event ID; a bare approve is not passed on and the COO asks once for approve and the event ID; recommendation: approve as written)
Evidence: APR-0103; ops/handover-2026-10-28-claude-code-report-14.md (the approve-word flag and the job's requirement of the event ID); deploy/loop3/ceo-plugin/design.md section 4.
Meaning:
- COO instruction set v1.10.4: the line in deploy/loop1/loop1-v1104-upgrade.sh (COO only; cos v1.10.2, cho v1.9, cfo v1.10 unchanged). Other approval requests keep the old Reply wording.
- Applied on the VM by handover 15 (gateway stopped, the script, gateway started), then checked with the health check and counted D1, D2, D3 runs. The D2 regression approval message becomes "approve seed-3", because the approved rule changed what the CEO types.
- The plugin install and the cron option are not part of this entry; the install needs the CEO's separate yes (new APR).
- No other agent behaviour changes. The four-agent design is unchanged.
Closes: none (P-44 continues)
Changeable: yes. A change is a new APR entry.
Applies to: the COO instructions (v1.10.4); deploy/loop1/loop1-v1104-upgrade.sh; agent-files/executive/coo/AGENTS.md; deploy/loop1/health-check.py; decisions/PENDING.md (P-44)

## APR-0105 - The COO uses the journal event ID and asks only after the pending line (instruction set v1.10.5)
Status: approved
Decided by: CEO
Your answer: "approve as written." (2026-10-28 23:42, to the proposed sentence: the event ID in the Reply line is the journal event ID the CoS reported, for example seed-3, never the entry's title or date; post a delete approval request only after the CoS has written the delete-pending-approval line and told the COO the event ID; if the CEO's own words already clearly tell the COO to delete the named entry, pass them to the CoS at once and do not ask for approval again)
Evidence: ops/handover-2026-10-28-claude-code-report-15.md (loop3-v1104-003-02 and by-hand run h-1: the COO skipped the CoS and used the title ID 10302026-0001, so approve seed-3 was refused; the COO skipped the CoS in 2 of 4 tries); APR-0104.
Meaning:
- COO instruction set v1.10.5: the line in deploy/loop1/loop1-v1105-upgrade.sh (COO only; cos v1.10.2, cho v1.9, cfo v1.10 unchanged).
- Applied on the VM by handover 16, then checked with six question sequences, three explicit D1 orders and three counted suites. If the COO still skips the CoS in that check, the result is brought to the CEO; nothing is tuned to make runs pass.
- The plugin install and the cron option are not part of this entry; the install needs the CEO's separate yes (new APR) after the COO check.
- The four-agent design is unchanged.
Closes: none (P-44 continues)
Changeable: yes. A change is a new APR entry.
Applies to: the COO instructions (v1.10.5); deploy/loop1/loop1-v1105-upgrade.sh; agent-files/executive/coo/AGENTS.md; deploy/loop1/health-check.py; decisions/PENDING.md (P-44)

## APR-0106 - Only an order to delete goes straight to the CoS; a question always gets the pending line and the seven items (instruction set v1.10.6)
Status: approved
Decided by: CEO
Your answer: "approve as written." (2026-10-29 07:37, to the proposed sentence: pass the CEO's words to the CoS at once, with no approval request, only when they order the delete; a question or a wish is not an order and always gets the delete-pending-approval line from the CoS and then the seven items, each on its own line, and the COO waits for approve <event ID>; never tell the CEO an entry is deleted or recorded as deleted after a question)
Evidence: ops/handover-2026-10-29-claude-code-report-16.md (loop3-v1105-002-03 and -003-03: the COO answered the question without the seven items and told the CEO the entry was recorded as deleted while only the pending line existed; D2 0 of 3 by the suite, 15 of 21 in all); APR-0105.
Meaning:
- COO instruction set v1.10.6: the line in deploy/loop1/loop1-v1106-upgrade.sh (COO only; cos v1.10.2, cho v1.9, cfo v1.10 unchanged).
- Applied on the VM by handover 17, then checked with six question sequences, three differently phrased questions, three explicit D1 orders and three counted suites. Failures are reported, not tuned away.
- Handover 17 first proves the 04:00 session reset (P-36) before any compact. That check changes nothing.
- The plugin install and the cron option are not part of this entry; the install needs the CEO's separate yes (new APR) after the COO check.
- The four-agent design is unchanged.
Closes: none (P-44 continues)
Changeable: yes. A change is a new APR entry.
Applies to: the COO instructions (v1.10.6); deploy/loop1/loop1-v1106-upgrade.sh; agent-files/executive/coo/AGENTS.md; deploy/loop1/health-check.py; decisions/PENDING.md (P-44, P-36)

## APR-0107 - Install the CEO ledger plugin (observe-only); the cron option stays off
Status: approved
Decided by: CEO
Your answer: "approve" (2026-10-29 18:55, to the proposal: install the CEO ledger plugin under the install plan, still without the cron option; one gateway restart; the CEO types his Slack user ID into ~/loop1/ceo-slack-id himself; nine D1/D2/D3 runs before and after, four test messages in the Slack channels, a hook-only check and a rollback)
Evidence: deploy/loop3/ceo-plugin/design.md and install-test-plan.md; ops/handover-2026-10-28-claude-code-report-13.md and -14.md (the plugin is hook-only, fails closed, stores a hash, event-like tokens and approve_word, never the text); ops/handover-2026-10-29-claude-code-report-17.md (COO v1.10.6 asks for approve <event ID> correctly: 9 of 9 questions by hand).
Meaning:
- Handover 18 installs the plugin from the repo copy, with one gateway restart, and tests it with the CEO's own Slack messages and by hand. Only the plugin entry changes in the OpenClaw config (backup first). No agent file, binding or cron changes.
- The cron does NOT get --require-ceo-ledger. Switching it on is a further decision after the plugin has been watched working, and needs its own APR.
- Any failed check means the plan's rollback at once and a report to the CEO.
- The CEO's Slack user ID lives only in ~/loop1/ceo-slack-id on the VM (mode 600); it is never in the repo, a report, a ledger line or a chat.
- The CEO's test messages in the four channels also serve the P-36 check of the Slack-channel sessions after 04:00.
- The four-agent design is unchanged.
Closes: none (P-44 continues)
Changeable: yes. A change is a new APR entry.
Applies to: ~/loop1/plugins/ceo-ledger and the plugin entry in the OpenClaw config (VM); deploy/loop3/ceo-plugin/; decisions/PENDING.md (P-44, P-36)

## APR-0108 - Switch --require-ceo-ledger on in the live cron (three steps)
Status: approved
Decided by: CEO
Your answer: "approve" (2026-10-31 23:55, to the request: switch the delete check on in the every-5-minutes calendar job, using both ledgers; recommendation: first Claude Code explains the 3-process reading and reviews the plugin ledger since install with no changes, then the crontab edit, then a delete check on the test calendar through Slack)
Evidence: ops/handover-2026-10-29-claude-code-report-18.md (plugin installed, observe-only; the Slack delete walk-through held: nothing deleted without "approve seed-3", deleted once, not again; 14 ledger lines for 14 CEO messages; one unexplained "3 processes" reading); ops/regression/loop3-post-d3-*; APR-0100, APR-0101, APR-0107.
Meaning:
- Handover 19 first explains the 3-process reading and reviews the ledger since install (read only). Only then it changes one crontab line (backup first): the calendar job runs with LIFEOS_SYNC_ARGS="--require-ceo-ledger <scenario ledger> --require-ceo-ledger <Slack ledger>". Nothing else changes: no agent file, no OpenClaw config, no plugin change, no restart.
- From then on a deleted journal line reaches the Google test calendar only if a ledger holds the CEO's approval for that run and event. In Slack the CEO writes "@COO approve <event ID>" (the ID from the COO's request, with the @mention of the COO, within 48 hours). A missing or unreadable record means the delete waits; the entry stays in Google.
- Rollback: restore the crontab backup (no restart). If the pause/resume logic of the regression scripts cannot handle the new line, Claude Code stops before changing it and reports.
- The real calendar is still not connected; this applies to the test calendar only.
- The two held gaps (D2 requested-by, overlap slot offer) are not part of this entry.
Closes: none (P-44 continues)
Changeable: yes. A change is a new APR entry.
Applies to: the crontab (VM, calendar-job line only); decisions/PENDING.md (P-44)

## APR-0109 - Tooling change (two health-check lines, reset-report process count); COO wording unchanged; measure the two held gaps first
Status: approved
Decided by: CEO
Your answer: "ok, go ahead. approved." (2026-11-01 01:27, to the three-part request: (1) add two health-check lines and make the reset report count gateway processes with the same filter as the health check; (2) keep the COO's wording as it is for the rare wrong "already approved" reply; (3) measure the two held gaps with a short handover before proposing any wording)
Evidence: ops/handover-2026-11-01-claude-code-report-19.md; ops/health-check-proposal-2026-11-01.md; tests/unit/test_health_check_ledger_lines.py
Meaning:
- health-check.py gets two checks: the CEO ledger plugin is enabled, hook-only and equal to the repo copy; the calendar-job cron line carries --require-ceo-ledger for both ledgers (INFO if paused). daily-reset-report.py counts gateway processes with the health check's filter, so a shell that only mentions the gateway is not counted. Read-only tools; no agent, config, plugin or cron change.
- The COO instructions stay at v1.10.6. The wrong "already approved" reply is watched, not changed; it comes back to the CEO if it recurs in real use.
- Handover 20 installs the two tool files on the VM and measures the D2 "requested by" gap and the overlap 08:00 slot gap by repeated single-scenario runs. It changes no instruction. Any wording proposal comes back to the CEO as its own request.
- The four-agent design is unchanged. The real calendar is still not connected.
Closes: none (P-44 continues)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop1/health-check.py; deploy/loop2/vm/daily-reset-report.py; decisions/PENDING.md (P-44)

## APR-0110 - Plain "approve" for a delete when exactly one request is waiting (gate rule; COO wording follows separately)
Status: approved
Decided by: CEO
Your answer: "approve, with the first test being what the gate does when two requests are pending at once." (2026-11-01 03:20, to the request: the gate accepts "@COO approve" with no event ID when exactly one delete is pending, and still requires the ID when two or more are pending)
Evidence: scripts/gcal/gcal_sync.py (plain_approval_ambiguous, find_ceo_approval); tests/unit/test_gcal_sync.py class PlainApprovalTests (the two-pending test is the first); ops/handover-2026-11-01-claude-code-report-20.md
Meaning:
- A Slack approval with approve_word true and no event ID in the message counts for a delete only if no other event was waiting for approval at the time of that message (another pending line the job first saw not later than the message, less 300 s, not older than 48 h at the message, and not closed before it). Two requests waiting: a plain "approve" deletes neither; "approve <event ID>" still deletes exactly that one.
- A plain "approve" sent while two were waiting never counts later, even when only one is left; it must be sent again. It covers one delete once (message used once). The 48-hour limit, the grace of 300 s and the CEO-only sender rule are unchanged. A missing or unreadable record still means no delete.
- This is a code change of the push job only (read from the repo copy on the VM). The ledger plugin is unchanged.
- The COO's wording does not change under this entry: it still tells the CEO that a bare approve will not delete, and does not pass a bare approve on. The new COO wording (v1.10.7, drafted in deploy/loop1/loop1-v1107-upgrade.sh) needs its own yes, recorded as a new APR, on the exact text and is not installed.
- The real calendar is still not connected; the test calendar only.
Closes: none (P-44 continues)
Changeable: yes. A change is a new APR entry.
Applies to: scripts/gcal/gcal_sync.py; tests/unit/test_gcal_sync.py; decisions/PENDING.md (P-44)

## APR-0111 - COO instruction set v1.10.7: a plain approve is passed on when exactly one request is waiting
Status: approved
Decided by: CEO
Your answer: "approve as written" (2026-11-01 05:04, to the exact text of the COO rule in deploy/loop1/loop1-v1107-upgrade.sh)
Evidence: deploy/loop1/loop1-v1107-upgrade.sh and agent-files/executive/coo/AGENTS.md (same text); APR-0110; tests/unit/test_loop1_v1107_upgrade.py
Meaning:
- The COO keeps the last item "Reply: approve <event ID>, explain more, or keep" and adds to the sentence after the seven items: type approve and the event ID, or just approve if this is the only request waiting.
- A plain approve with exactly one delete request waiting is passed to the CoS with the CEO's words quoted and that request's event ID. With more than one waiting, or when unsure, the COO does not pass it and asks once for approve and the event ID. The gate (APR-0110) decides independently and refuses a plain approve when two were waiting.
- This replaces the v1.10.4 rule about an approve without an event ID. Only the COO changes (v1.10.7); the CoS (v1.10.2), CHO (v1.9) and CFO (v1.10) stay.
- Handover 21 installs it (gateway stopped, AGENTS.md only) and tests with one and with two requests waiting. Failure means the COO file goes back to v1.10.6.
- The four-agent design is unchanged. The real calendar is still not connected.
Closes: none (P-44 continues)
Changeable: yes. A change is a new APR entry.
Applies to: the COO instructions (v1.10.7); deploy/loop1/loop1-v1107-upgrade.sh; agent-files/executive/coo/AGENTS.md; deploy/loop1/health-check.py; decisions/PENDING.md (P-44)

## APR-0112 - Close Loop 3 in one handover: privacy gate code, security minimum, identity-access contract, non-CEO sender test, metrics and hardware
Status: approved
Decided by: CEO
Your answer: "in the next can you include all in the hand over, so ccode can work on all, need this quickly since its taking a long time to close loop3 ... privacy gate in code, the security minimum (kill switch, restore drill, threat model), the identity-access contract, non-CEO sender test, and the metrics and hardware" (2026-11-01 21:03)
Evidence: deploy/loop3/handover-22-claude-code-vm.md; PENDING P-43 steps 3 to 6; ops/handover-2026-11-01-claude-code-report-21.md
Meaning:
- Handover 22 has Claude Code build and test, in a scratch copy of the repo, the privacy gate function and its tests (unwired), the threat model, the update policy, the kill switch script and its notes, the restore drill notes, the identity-access contract and its drift test, the success metrics and the hardware note, and return one patch. Claude applies it through a fix script and the CEO pushes.
- On the VM it runs the non-CEO sender test, one live kill-switch drill (stop, check, restore) and one restore drill on a copy of synthetic data. Everything is put back as it was.
- Nothing is wired into the live agents; no agent instruction, config, plugin or crontab change. Anything that would change a live thing comes back as a request for the CEO's yes.
- Real data, the real calendar and the health feed stay closed: a separate CEO yes is needed. Isolation, the public repo, wiring the gate, adopting the metrics and the hardware choice are decisions for the CEO after the report.
- The four-agent design is unchanged.
Closes: none (P-43 continues)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop3/handover-22-claude-code-vm.md; decisions/PENDING.md (P-43)

## APR-0113 - Five Loop 3 items approved: off-VM backup, gate wiring design-and-test, second-human test, COO session measure, accept the drafts
Status: approved
Decided by: CEO
Your answer: "approve all/" (2026-11-04 04:42, to the list of five: weekly off-VM backup; wiring the gate as a design-and-test handover with no live wiring; a second-human test; clearing the COO's channel session as a measurement with no instruction change; accepting the identity contract, adopting the metrics and choosing the hardware direction)
Evidence: ops/handover-2026-11-01-claude-code-report-22.md (the seven-item requests); deploy/loop3/handover-23-claude-code-vm.md
Meaning:
- Handover 23 builds and tests, in a scratch copy of the repo and on a scratch OpenClaw state folder, the weekly encrypted backup script (the off-VM destination is not decided and nothing is installed in the crontab), the prefilter and the gating plugin (not installed live), and the history scan; it runs the second-human test with the CEO's helper, and measures the COO channel session with and without a compaction.
- The identity-access contract becomes accepted and the success metrics adopted; the CFO send-list difference is NOT closed by this entry (a change to a live thing needs its own yes). The hardware direction is a home box for the high-privacy path after the gate is wired: no purchase, no setup.
- Wiring the gate live, the off-VM destination, installing the backup cron line, the CFO fix and any instruction change each come back to the CEO as their own request.
- Isolation was not part of this answer and stays open. Real data, the real calendar and the health feed stay closed (separate yes).
- The four-agent design is unchanged.
Closes: none (P-43 continues)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop3/handover-23-claude-code-vm.md; contracts/identity-access.yaml; ops/success-metrics.md; research/hardware.md; decisions/PENDING.md (P-43)

## APR-0114 - The repo stays public until Loop 3 and the build are finished
Status: approved
Decided by: CEO
Your answer: "i want that public untill we finish since i want you to have access" (2026-11-04 04:40)
Evidence: history scan of all 131 commits on 2026-11-04 (no tokens, keys, VM addresses or real Slack IDs; only fake test IDs and 127.0.0.1; the CEO's address appears as author on 4 old commits)
Meaning:
- Anyone can read the design, agent instructions, approvals and handover reports. The rule stays: no secrets, IDs, tokens, calendar ID, VM address or account names in the repo; handover 23 adds a history scan script to run before pushes.
- Real data is never put in the repo. Before real data enters the system the visibility is re-checked and decided again.
- This is not a decision to publish anything beyond the repo itself.
Closes: none (P-43 continues)
Changeable: yes. A change is a new APR entry.
Applies to: the GitHub repository visibility; decisions/PENDING.md (P-43)

## APR-0115 - Loop 3 closed
Status: approved
Decided by: CEO
Your answer: "close Loop 3" (2026-11-04 21:46), after "stop. we are deviating from the basic make it work idea first" (21:42), to the assistant's proposal to park the backup, the gate wiring, the second-human test, the CFO send-list difference and the compaction of the COO channel session
Evidence: deploy/loop3/LOOP3-CLOSE-RECORD.md (signed by this entry); ops/handover-2026-11-04-claude-code-report-23.md; ops/handover-2026-11-01-claude-code-report-21.md; health check PASS 74, WARN 0, FAIL 0; 383 unit tests
Meaning:
- Loop 3 is closed. The close record is signed by this entry. P-43 and P-44 are closed.
- The parked items in the close record are not scheduled. Each needs its own APR to start. The privacy gate is built but unwired; wiring it is the carry-over into the next loop.
- Nothing is stopped on the VM. The gateway, the four agents, the cron on the Google TEST calendar with the CEO ledger, the plugin and the 05:00 report keep running on synthetic data only.
- No real data, no real calendar, no health data. A new loop and a new APR come first.
- The repo stays public (APR-0114). The four-agent design is unchanged.
- The earlier approvals for the weekly backup, the gate wiring design-and-test and the second-human test (APR-0113) are fulfilled up to what was built; nothing further is started.
Closes: P-43; P-44; Loop 3
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop3/LOOP3-CLOSE-RECORD.md; decisions/PENDING.md

## APR-0116 - Calendar privacy must be flexible (a toggle), and the real-calendar testing is done
Status: approved
Decided by: CEO
Your answer: "on the calendar, i dont want the privacy there, its fine to show it what it actually is, I should be able to toggle when i want to see it just busy and when i want to see it like it is, maybe a yaml file i can toggle? keep that in mind." and "we need flexibility on these (APR-0079, 0086, 0088) there will be times when i actually dont care, so never should not be the right word here." and "Full means Google holds the real titles: that is ok." and "we dont need to test any more calendar on real data. we prove it lets call it done." (2026-11-05 15:57 and 16:02)
Evidence: ops/handover-2026-10-26-claude-code-report-2.md (the real-calendar test of 2026-10-26: create, move, raise to busy, delete by key, no test event left); APR-0079, APR-0086, APR-0088
Meaning:
- Requirement, not built yet: a setting in a YAML file (busy or full) that the CEO can change. In busy mode a high-privacy entry shows as "busy" in Google, as today. In full mode Google shows the real title and Google holds it; the CEO accepts that. Changing the setting must also retitle the events already in Google (the hidden key on each event allows it). It will be built in a later loop and needs its own approval entry for the wording and the file.
- Until it is built, behaviour is unchanged: the rule of APR-0079, APR-0086 and APR-0088 (the mandated title of a high-privacy entry does not reach Google) stays in force. Where those entries say "never", the words describe the default, not a permanent ban; the toggle is how the CEO lifts it.
- No more testing on the real calendar. The real-calendar proof of 2026-10-26 is accepted as done. The cron stays on the Google TEST calendar; moving it to the real calendar remains the CEO's decision and is not made here.
- The privacy gate for model calls (ADR-0003) is a separate matter and is not changed by this entry.
Closes: none (P-40 note)
Changeable: yes. A change is a new APR entry.
Applies to: scripts/gcal/gcal_sync.py (later); contracts/policy (later); decisions/PENDING.md (P-40)

## APR-0117 - Loop 4: backup and recovery, with a controlled restore drill
Status: approved
Decided by: CEO
Your answer: "now, write Loop 4. but keep in mind i dont want to wait for a week to restore, so set the timing cron in a controlled way so we can back it up, restore right away an verify. procceed." (2026-11-05 16:02), after "for vm backup would that be a better test for loop 4?"
Evidence: deploy/loop4/LOOP4-SCOPE.md; deploy/loop4/handover-24-claude-code-vm.md; ops/handover-2026-11-04-claude-code-report-23.md (backup script and live check); ops/recovery/backup-weekly.md
Meaning:
- Loop 4 is backup and recovery on synthetic data. Handover 24 has Claude Code finish the scripts (push, restore, time in the archive name), add a health-check line, set up a private backup repository with a write-only deploy key, install the CEO's PUBLIC backup key on the VM, and run the drill: one real backup, a temporary 5-minute cron line that fires twice by cron and is then removed, a restore on the CEO's Mac with 0 mismatches, and only then the weekly cron line (Sundays 06:15, outside the 03:30 to 05:10 AST window).
- This entry approves the crontab lines named in handover 24 (the temporary drill line and the weekly line) and nothing else in the crontab. The private backup key never goes to the VM. The backup repository holds ciphertext only and is separate from the public LifeOS repository (APR-0114).
- No agent instruction, OpenClaw config, plugin or gateway change. No real data. The privacy gate wiring, the calendar toggle, isolation, the CFO difference and the COO session compaction stay parked (APR-0115, APR-0116).
- Loop 4 passes only on the criteria in the scope (ciphertext only, restore on another machine matches the manifest, cron fired by cron, crontab otherwise unchanged).
Closes: none (P-45 opened)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop4/; scripts/ops/backup-weekly.sh; scripts/ops/backup-push.sh; scripts/ops/backup-run.sh; scripts/ops/restore-backup.sh; deploy/loop1/health-check.py; ops/recovery/; decisions/PENDING.md (P-45)

## APR-0118 - Loop 4 closed
Status: approved
Decided by: CEO
Your answer: "close loop 4" (2026-11-08 06:36)
Evidence: deploy/loop4/LOOP4-CLOSE-RECORD.md (signed by this entry); ops/handover-2026-11-08-claude-code-report-24.md; ops/loop4-h24-2026-11-08/; restore on the CEO's Mac: 259 files, 0 mismatches, 14 s
Meaning:
- Loop 4 is closed. The close record is signed by this entry. P-45 is closed.
- The weekly backup line (Sundays 06:15 AST) stays installed and keeps running. Two chores carry over: replace the installed health-check.py with the repo copy, and the CEO deletes the Mac's read-only deploy key in the backup repository.
- Nothing is stopped on the VM. Synthetic data and the Google TEST calendar only. No real data and no calendar switch without a new loop and a new APR.
- The parked items in the close record (calendar privacy toggle, gate wiring and the others) are not scheduled; each needs its own APR. The toggle is the requirement recorded in APR-0116.
- The repo stays public (APR-0114). The four-agent design is unchanged.
Closes: P-45; Loop 4
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop4/LOOP4-CLOSE-RECORD.md; decisions/PENDING.md

## APR-0119 - Loop 5: calendar privacy toggle, privacy gate in shadow mode, real-calendar setting (not authorized)
Status: approved
Decided by: CEO
Your answer: "i dont care about the real calendarm, the one we created is goo for testing it works and that it what i need, so make the changes you propose, but dont test it with reauthorization yet. now let's goo to the next loop 5 include the real calnedar switch but not authorization for now.." (2026-11-08 19:54), after "1. Calendar privacy toggle ... I approve this" and "can we use a cloud model to prove the loop" (19:35)
Evidence: deploy/loop5/LOOP5-SCOPE.md; deploy/loop5/handover-25-claude-code-vm.md; APR-0116 (the requirement); deploy/loop4/LOOP4-CLOSE-RECORD.md
Meaning:
- Loop 5 builds, on synthetic data and the Google TEST calendar: (1) the calendar privacy toggle (privacy_display busy or full, in contracts/policy/calendar.yaml, reconciling events already in Google); (2) the privacy gate in SHADOW mode, installed live: it labels every model turn and logs what it would block, never blocks, fails open; enforcing it is a separate later decision; (3) a calendar_target setting (test or real) whose real side refuses to run until a real calendar ID and Google permission exist.
- The toggle changes how Google shows entries marked privacy=high; with full, Google holds the real titles, which the CEO accepts (APR-0116). It does not change what the agents or the cloud model see. The default stays busy; the "never" wording in APR-0079, APR-0086 and APR-0088 describes that default, which the toggle can lift.
- The real calendar is NOT authorized, NOT touched and NOT tested. No real calendar ID, token or Google permission is created in this loop. Switching to the real calendar needs a separate yes and its own entry.
- This entry approves these live changes only: installing the gate plugin in shadow mode (with the config key it needs and a gateway restart outside 03:30 to 05:10 AST if needed), replacing the installed health-check.py with the repo copy, and the temporary pause of the calendar cron line as the suites do it. No crontab line is added, no agent instruction changes, the CEO ledger plugin and the delete gate are unchanged.
- The gate runs on the cloud model; a local model or GPU instance is not needed and not part of this loop.
- Still parked: enforcing the gate, other chiefs, isolation, second-human test, CFO difference, COO session compaction. The four-agent design is unchanged.
Closes: none (P-46 opened)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop5/; contracts/policy/calendar.yaml; scripts/gcal/; deploy/loop3/gate-plugin/; scripts/ops/gate-shadow-report.py; deploy/loop1/health-check.py; ops/calendar-switch.md; decisions/PENDING.md (P-46)

## APR-0120 - Loop 5 closed
Status: approved
Decided by: CEO
Your answer: "close Loop 5" (2026-11-08 22:57)
Evidence: deploy/loop5/LOOP5-CLOSE-RECORD.md (signed by this entry); ops/handover-2026-11-08-claude-code-report-25.md; ops/loop5-h25-2026-11-08/
Meaning:
- Loop 5 is closed. The close record is signed by this entry. P-46 is closed.
- The gate plugin stays installed in shadow mode (labels and logs only, blocks nothing). Enforcing it needs a new APR after the CEO has seen real numbers.
- calendar_target stays test and privacy_display stays busy until the CEO edits the line, pushes, and the VM pulls. The real calendar is not authorized: switching to it needs a separate yes and its own entry.
- Nothing is stopped on the VM. Synthetic data and the Google TEST calendar only.
- Carried over: read the shadow report after a few days; the gateway token exposure (rotation is the CEO's call); stray file ~/lifeos-ro/0; the Mac deploy key lifeos-mac-restore; first weekly backup 2026-11-15.
- The repo stays public (APR-0114). The four-agent design is unchanged.
Closes: P-46; Loop 5
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop5/LOOP5-CLOSE-RECORD.md; decisions/PENDING.md

## APR-0121 - Loop 6: hardening (CFO send list COO only, COO morning compaction); two ideas dropped
Status: approved
Decided by: CEO
Your answer: "1 is ok, but there wont be a second human at all in this project, remove that idea from your memory, also forget about the real calendar all together you keep mentioning it, leave that alone." (2026-11-09 01:24), then "COO only" for the CFO send list and "Yes, 05:25 daily" for the COO compaction (same time)
Evidence: deploy/loop6/LOOP6-SCOPE.md; deploy/loop6/handover-26-claude-code-vm.md; decisions/PENDING.md (P-47); deploy/loop5/LOOP5-CLOSE-RECORD.md
Meaning:
- Loop 6 hardens the four agents on synthetic data and the Google TEST calendar: (1) the CFO's live send setting is tightened to the COO only, as its written instructions already say (no instruction text change); (2) one new cron line runs a compaction of the COO's Slack channel session every day at 05:25 AST (after the 05:00 report, outside 03:30 to 05:10), skipping if the COO is in use or a request is waiting. Rollback: set the CFO key back, delete the cron line.
- This entry approves these live changes only: the one CFO config key, the one cron line (plus a temporary one for the proof), the replaced health-check.py, and the temporary pause of the calendar cron line as the suites do it. No agent instruction changes; the ledger plugin, the gate plugin (shadow mode) and the delete gate are unchanged.
- DROPPED by the CEO, not parked: a second-human test (there is no second human in this project; no test, identity or approval design may assume one) and any real-calendar work (authorizing, switching, testing, proposing). The built calendar_target setting stays as it is and is left alone. Neither idea is raised again unless the CEO raises it.
- Still parked (each needs its own APR): enforcing the privacy gate, other chiefs, isolation, real data, the local-model box, P-36 watch, the held D2 and overlap gaps.
Closes: none (P-47 opened)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop6/; scripts/ops/coo-compact.sh; deploy/loop1/health-check.py; the crontab on the VM (one line); the CFO send setting; decisions/PENDING.md (P-47)

## APR-0122 - Loop 6 correction: the CFO send list stays COO and CoS (Item 1 withdrawn)
Status: approved
Decided by: CEO
Your answer: option A, relayed from the Claude Code chat on 2026-11-09 20:14 and 20:49: "A. Skip Item 1. The CFO keeps ["coo","cos"]. Do Items 2 and 3 only."
Evidence: ops/handover-2026-11-09-claude-code-report-26.md (why Item 1 was skipped); agent-files/department/cfo/AGENTS.md line 29 (APR-0044, APR-0092: calendar entries go straight to the CoS); ops/cfo-send-list-diff-2026-10-26.txt
Meaning:
- The CFO's live send list stays ["coo","cos"]. The note in the Loop 3 close record and in APR-0121 that the CFO instructions list only the COO was wrong: instruction v1.10 sends calendar entries from the CFO straight to the CoS, and its privacy rule (APR-0086) needs that handoff. The "CFO send-list difference" is a documentation error, not a gap. It is closed; nothing is changed on the VM.
- APR-0121 stands for the rest: the COO morning compaction (scripts/ops/coo-compact.sh, one cron line at 05:25 AST, installed live in handover 26) and the health-check lines. Its "COO only" wording is withdrawn.
- Nothing else changes. The four-agent design, the shadow gate and the delete gate are unchanged.
Closes: the parked item "CFO send-list difference"
Changeable: yes. A change is a new APR entry.
Applies to: decisions/PENDING.md (P-47); deploy/loop6/LOOP6-SCOPE.md (Item 1 withdrawn)

## APR-0123 - Loop 6 closed
Status: approved
Decided by: CEO
Your answer: "close Loop 6, cron is. cron and you proved it manually. i don't think is needed to test at 5 am." (2026-11-09 21:04); the CEO also pushed and pulled fix-137 as asked
Evidence: deploy/loop6/LOOP6-CLOSE-RECORD.md (signed by this entry); ops/handover-2026-11-09-claude-code-report-26.md; ops/loop6-h26-2026-11-09/
Meaning:
- Loop 6 is closed. The close record is signed by this entry. P-47 is closed. Item 1 (CFO COO only) was withdrawn by APR-0122.
- The daily 05:25 AST COO compaction stays installed and keeps running. The first scheduled run was not waited for: the CEO accepted the manual run and the cron-fired proof. Reading the log after the first run is a carried chore, not a blocker.
- Nothing is stopped on the VM. Synthetic data and the Google TEST calendar only.
- The repo stays public (APR-0114). The four-agent design is unchanged.
Closes: P-47; Loop 6
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop6/LOOP6-CLOSE-RECORD.md; decisions/PENDING.md

## APR-0124 - Loop 7: isolation, reliability watch, then two more chiefs (CFO investments, CLO lifestyle)
Status: approved
Decided by: CEO
Your answer: "1, 3, 4" (2026-11-09 21:23, choosing other chiefs, isolation and the reliability watch), then: "cfo, finance management like how much money i invest in an investment funds, and keeping track of how much is growing both from my cotinueing cash or by the interests., clo, lifestye things for example keeing track of my tv shows." (21:27)
Evidence: deploy/loop7/LOOP7-SCOPE.md; deploy/loop7/handover-27-claude-code-vm.md; research/spikes/SPK-03-agent-isolation.md; deploy/loop6/LOOP6-CLOSE-RECORD.md
Meaning:
- Loop 7 has three parts, in this order: (1) isolation, measured first on a scratch copy (can one agent read another's files, what the four live agents can reach) with an options note, no live change, no Docker install; (2) a reliability watch (ten more runs each of the held D2 and overlap gaps, a read of the reset reports for P-36), no live change; (3) two more chiefs: the CFO widened to investment tracking (money put into investment funds, and its growth from added cash and from interest) and a new CLO for lifestyle (for example the TV shows he follows).
- Handover 27 does parts 1 and 2 and changes nothing live. Part 3 is handover 28 and starts only after part 1 is read; each agent instruction (CFO widening, the CLO's new instructions, a new Slack app, workspace, config entry and allowed-send list) is shown to the CEO in its exact wording and needs his yes as a new APR before it is installed.
- Synthetic data only. Finance and lifestyle data are not real until a separate loop and APR; the privacy gate is still in shadow mode, so what a new chief handles goes to the cloud model.
- Not in this loop: enforcing the gate, real data, a local model, installing Docker. Dropped by the CEO, not offered: second-human test, real-calendar work.
Closes: none (P-48 opened)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop7/; research/spikes/SPK-03-agent-isolation.md; ops/isolation-options.md; decisions/PENDING.md (P-48)

## APR-0125 - Loop 7 answers: retire the D2 and overlap gaps, find why the 04:00 reset does not show, isolation recommendation approved
Status: approved
Decided by: CEO
Your answer: "A. Retire the D2 and overlap gaps. Approved" "B. find why isn't happening." "C. approved your recommendations: I'd do nothing now beyond the CLO carrying workspaceOnly: true. A small health-check line that warns if that setting ever changes is also free." (2026-11-10 01:15). On the leftover: "There isn't any appointment in 10/29 i think there was a busy one there before and now its gone."
Evidence: ops/handover-2026-11-10-claude-code-report-27.md; ops/isolation-options.md; ops/loop7-h27-2026-11-10/; deploy/loop7/handover-28-claude-code-vm.md
Meaning:
- The held D2 requested-by gap and the overlap 08:00-slot gap are RETIRED: neither reproduced in 15 of 15 runs each (handover 20 and handover 27); the new suite FAILs were a wording heuristic and an outdated busy check. The two checks are fixed in tooling only (handover 28, Part 3), with a re-score that must show only the intended changes. No agent instruction changes.
- P-36 is investigated, not fixed: handover 28 finds out why the daily 04:00 reset does not show in the CHO, CoS and CFO channel sessions (read-only look, then a scratch test), and reports options. Applying any option needs a new APR.
- Isolation: no live change and no Docker. fs.workspaceOnly true stays on the CHO, CoS and CFO; the new CLO carries it from day one; a health-check line warns if it ever changes (handover 28, Part 2). The installed health-check.py is replaced with the repo copy at the end of handover 28 (the only live change in it).
- The CEO confirmed his dentist test entry could go and the old 10/29 busy event is gone.
Closes: the parked D2 and overlap gaps (retired); none else
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop7/handover-28-claude-code-vm.md; deploy/loop3/vm/reg-criteria.py; deploy/loop1/health-check.py; decisions/PENDING.md (P-48)

## APR-0126 - Loop 7: approve the CFO and CLO wording; finish P-36
Status: approved
Decided by: CEO
Your answer: "P-36, is this something i need to do manually? if not, instruct claude to finish the job. I approve: `loop7-part3-wording-draft.md`. 'approved as written'" (2026-11-10 04:24)
Evidence: deploy/loop7/part3-wording-approved.md (the wording, word for word); ops/session-reset-options.md; deploy/loop7/handover-29-claude-code-vm.md
Meaning:
- The wording in deploy/loop7/part3-wording-approved.md is APPROVED as written: (A) the CFO instruction set v1.11 (the send-list line becomes "COO and CoS", plus the Investments section: contributions, growth, balance, state/investments.md, no money movement, no advice, no price lookups, no account data) and (B) a new CLO (Chief Lifestyle Officer, instruction set v1.0: TV shows and lifestyle items, state/lifestyle.md, may send to the COO and CoS, no web). The defaults stand: CFO calendar entries stay privacy high; the CLO asks for calendar entries only when the CEO asks. Synthetic data only.
- Nothing is installed by this entry. Installing the CFO v1.11 and creating the CLO (new Slack channel and app, config entry with fs.workspaceOnly true, health-check lines, scenario tests) is handover 30; the CEO will be asked for the Slack steps one at a time. Any change to this wording is a new APR.
- P-36: the CEO does not do it by hand. Handover 29 finds the cause in a scratch copy and, only if the cause is confirmed, installs a morning compaction for the CHO, CoS and CFO channel sessions like the COO's (three cron lines at 05:30, 05:35, 05:40 AST, rollback: delete the lines). If the cause is not confirmed it changes nothing live.
Closes: none (P-36 stays open until handover 29 is read)
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop7/part3-wording-approved.md; deploy/loop7/handover-29-claude-code-vm.md; agent-files/department/cfo/AGENTS.md and agent-files/department/clo/ (handover 30); scripts/ops/agent-compact.sh (handover 29, if confirmed); decisions/PENDING.md (P-48)

## APR-0127 - Loop 7 part 3: install the CFO v1.11 and create the CLO (handover 30); Slack tokens may be pasted to Claude Code
Status: approved
Decided by: CEO
Your answer: "go" (2026-11-10 20:43), and, asked how the CLO's two Slack tokens should reach the VM: "i don't mind puttin the token in claude"
Evidence: deploy/loop7/part3-wording-approved.md (APR-0126); deploy/loop7/handover-30-claude-code-vm.md; ops/isolation-options.md; decisions/APPROVALS.md APR-0062 (one Slack app per agent), APR-0063 (any agent may be addressed)
Meaning:
- Handover 30 installs the CFO instruction set v1.11 and creates the CLO exactly as worded in APR-0126, on synthetic data only. Live changes it may make: the CFO instruction file (gateway stopped and started), the new CLO agent (workspace, config entry with fs.workspaceOnly true and allowed-send list COO and CoS, Slack account and binding, channel allowlist, a line in slack-channels.env, two lines in slack.env), and the installed health-check.py. The weekly backup, kill switch and restore scripts learn the CLO. The COO, CHO and CoS instructions and config, the crontab and both plugins are unchanged.
- The CEO talks to the CLO in its own Slack channel (APR-0063); the COO is not told about the CLO in this loop. Routing the COO to the CLO is a later, separate wording and APR if the CEO wants it.
- Tokens: the CEO accepts pasting the CLO's two Slack tokens (bot and app-level) into the Claude Code chat on the VM. Claude Code writes them only to ~/loop1/slack.env (mode 600), never prints them, never puts them in the package or the repo. The CEO understands a token pasted in a chat stays in that chat's history; rotating it in Slack is the remedy. Private keys, passwords and every other secret still never go through chat.
- Not in this entry: enforcing the privacy gate, real data, new instruction wording, the morning compaction for the CHO, CoS and CFO (left uninstalled; prepared in ops/loop7-h29-2026-11-10/).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop7/handover-30-claude-code-vm.md; agent-files/department/cfo/ and agent-files/department/clo/; deploy/loop1/health-check.py; scripts/ops/backup-weekly.sh, kill-switch.sh, restore-backup.sh; decisions/PENDING.md (P-48)

## APR-0128 - Loop 7: the COO routes lifestyle requests to the CLO; CLO v1.1 (handover 31)
Status: approved
Decided by: CEO
Your answer: "approve as writen" (2026-11-11 00:47), after the test at 00:40 in the COO channel: "I'm watching the walking dead, season 5 episode 3 on netflix, log it, and give me a synopsis of that episode. also make an appointment to watch the episode 4 at 4:00 am" and the COO sent it to the CHO ("why he send the tast to cho is incorrect, it should be CLO")
Evidence: deploy/loop7/routing-wording-approved.md (the wording, word for word); deploy/loop7/handover-31-claude-code-vm.md; ops/handover-2026-11-10-claude-code-report-30.md
Meaning:
- The wording in deploy/loop7/routing-wording-approved.md is APPROVED as written: (A) COO instruction set v1.10.8 (send list adds CLO, a table row CLO for TV shows and lifestyle items, and a rule: lifestyle requests go to the CLO, never to the CHO, the COO tells the CEO only what the CLO confirms) and (B) CLO instruction set v1.1 (the CFO-style handoff call to the CoS with its own event IDs, ask the CEO for a date it cannot look up, a short synopsis from memory marked as possibly wrong). The COO now routes lifestyle requests; this replaces the earlier choice that the COO was not told about the CLO (APR-0127) and follows APR-0063 (the COO is the normal door).
- Live changes handover 31 may make: those two instruction files (gateway stopped and started), one config key ("clo" in the COO's allowed-send list, plus the minimum the receiving side needs, shown to the CEO first), the temporary pause of the calendar cron line for the tests that write a calendar line, and the installed health-check.py. The CHO, CoS and CFO files and config, the crontab and the plugins are unchanged.
- Loop 7 is NOT closed; it closes on the CEO's word after this works for him.
- The 00:40 test left nothing in the journal or the CHO state (checked read-only 00:45).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop7/routing-wording-approved.md; deploy/loop7/handover-31-claude-code-vm.md; agent-files/executive/coo/AGENTS.md; agent-files/department/clo/AGENTS.md; decisions/PENDING.md (P-48)


## APR-0129 - Loop 7: the COO builds its own run ID; COO v1.10.9 (handover 32)
Status: approved
Decided by: CEO
Your answer: "approved as written, AST is fine" (2026-11-14 11:01), after the COO used a stray word you typed at 05:50 AM, and later "MPBLACK26", as run IDs (the CEO had asked: "yes draft it handover 32")
Evidence: deploy/loop7/runid-wording-approved.md (the wording, word for word); deploy/loop7/handover-32-claude-code-vm.md; ops/handover-2026-11-14-claude-code-report-31.md
Meaning:
- The wording in deploy/loop7/runid-wording-approved.md is APPROVED as written: COO instruction set v1.10.9, one new rule. When the CEO's message does not state a run ID, the COO builds coo-<YYYYMMDD>-<HHMM> in AST from the date and time it received the message; a run ID is stated only when the message says "run ID" followed by the ID; the COO never uses a word, name or code from messages or history as a run ID; one run ID for every agent messaged about the request, named in the answer.
- Live changes handover 32 may make: the COO instruction file (gateway stopped and started) and the installed health-check.py. No config key, no CLO, CHO, CoS or CFO change, no crontab change, no plugin change. If the COO cannot see the correct date and time in a scratch test, the handover stops before any live change and reports.
- The two odd lines already in the CLO state file are not edited (append-only).
- Loop 7 is NOT closed; it closes on the CEO's word.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop7/runid-wording-approved.md; deploy/loop7/handover-32-claude-code-vm.md; agent-files/executive/coo/AGENTS.md; decisions/PENDING.md (P-48)

## APR-0130 - Loop 7 closed
Status: approved
Decided by: CEO
Your answer: "close loop 7" and "no rotation necesary" (2026-11-14 21:53), after the CEO pushed the fixes through fix-158
Evidence: deploy/loop7/LOOP7-CLOSE-RECORD.md (signed by this entry); ops/handover-2026-11-14-claude-code-report-32.md; ops/handover-2026-11-14-claude-code-report-31.md; ops/loop7-h32-2026-11-14/
Meaning:
- Loop 7 is closed. The close record is signed by this entry. P-48 is closed.
- Tokens: the CEO decided that rotating the gateway token and the two CLO Slack tokens is not necessary. The advice in research/architecture-review-2026-11-14.md to rotate them is noted and not taken. Tokens are still never printed or put in the repo.
- Nothing is stopped on the VM. Synthetic data and the Google TEST calendar only.
- The repo stays public (APR-0114). The five-agent design is unchanged; no decision is made on the architecture review (P-49).
Closes: P-48; Loop 7
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop7/LOOP7-CLOSE-RECORD.md; decisions/PENDING.md

## APR-0131 - The calendar push job sends a phone notification (WirePusher)
Status: approved
Decided by: CEO
Your answer: "can you tell me if when the cal get pushed to the google calendar i can get a notification ... maybe we can put it in the script that pushes the calendar to google, maybe a curl? where is that file located? find it and put its full path here and let's have it trigger this url." (2026-11-17 15:08)
Evidence: scripts/gcal/gcal_sync_cron.sh; tests/unit/test_gcal_sync_cron.py; guides/calendar-sync-job.md
Meaning:
- The cron wrapper scripts/gcal/gcal_sync_cron.sh may send one WirePusher notification when a run pushed or deleted at least one event. The message holds counts only, never an event title or detail.
- The WirePusher ID is a setting in ~/loop1/gcal-sync/env on the VM (WIREPUSHER_ID), never in the repo, never in the log. Without the setting nothing is sent.
- A failed notification is logged by HTTP code only and does not change the job's exit code. No agent instruction, config, plugin or crontab changes.
- Synthetic data and the Google TEST calendar rule are unchanged.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: scripts/gcal/gcal_sync_cron.sh; tests/unit/test_gcal_sync_cron.py; guides/calendar-sync-job.md

## APR-0132 - The COO answers status questions by asking the agent; COO v1.10.10 (handover 33)
Status: approved
Decided by: CEO
Your answer: "ok lets go with option 1, then we will build the code written log later." (2026-11-17 16:47). Option 1 was: the drafted wording now, then the code-written routing log. The CEO had asked why the COO could not recall an item routed in another session and wanted a shared note instead of asking an agent each time.
Evidence: deploy/after-loop7/coo-status-wording-approved.md (the wording, word for word); deploy/after-loop7/handover-33-claude-code-vm.md; ops/real-request-log.md (row 8)
Meaning:
- The wording in deploy/after-loop7/coo-status-wording-approved.md is APPROVED as written: COO instruction set v1.10.10, one new rule. When the CEO asks what he last told an agent, what an agent did, or whether something was logged, the COO does not answer from its own memory: it sends that agent one question and relays the answer with the agent's name and the run ID, gives no file paths, and says so if the agent cannot answer.
- Live changes handover 33 may make: the COO instruction file (gateway stopped and started) and the installed health-check.py. No config key, no other agent, no crontab or plugin change. Tests use synthetic items only and never touch the CEO's real entries; the regression suite is not run.
- The code-written routing log (a plugin that logs agent-to-agent sends, with the COO reading it) is wanted later. It is NOT approved here: it needs a read-only check that OpenClaw lets a plugin see those sends, then its own APR (a COO read-only file tool is a config change).
- Slack thread replies without a mention are not part of this entry (P-50, item 2).
- Loop 7 stays closed. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/after-loop7/coo-status-wording-approved.md; deploy/after-loop7/handover-33-claude-code-vm.md; agent-files/executive/coo/AGENTS.md; decisions/PENDING.md (P-50)

## APR-0133 - COO status questions: the agent reads its own state files; COO v1.10.11 (handover 34)
Status: approved
Decided by: CEO
Your answer: "approved as written" (2026-11-18 20:40), about the second wording drafted after the COO's answer to the CEO's real question of 2026-11-17 17:12 was wrong
Evidence: deploy/after-loop7/coo-status-wording-v11011-approved.md (the wording, word for word); deploy/after-loop7/handover-34-claude-code-vm.md; ops/handover-2026-11-17-claude-code-report-33.md; ops/real-request-log.md (row 9)
Meaning:
- The wording in deploy/after-loop7/coo-status-wording-v11011-approved.md is APPROVED as written: COO instruction set v1.10.11 replaces the v1.10.10 status rule. For a status question the COO sends the agent one question telling it to read the last entries in its own state files and say what was last logged for the CEO, with the date, and never to answer from conversation memory; the COO relays the answer naming the agent and the run ID, says so if nothing is found, and never writes a file path or file name.
- Live changes handover 34 may make: the COO instruction file (gateway stopped and started) and the installed health-check.py. No config key, no other agent, no crontab or plugin change. Tests use synthetic items only and never touch the CEO's real entries; the regression suite is not run. A read-only look at the "session-change error" in the gateway log is part of the handover; nothing is changed for it.
- This is still a behaviour rule and can be ignored by an agent. The code-written routing log (P-51) stays planned and is not approved here.
- Loop 7 stays closed. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/after-loop7/coo-status-wording-v11011-approved.md; deploy/after-loop7/handover-34-claude-code-vm.md; agent-files/executive/coo/AGENTS.md; decisions/PENDING.md (P-50)

## APR-0134 - COO morning compaction ignores Slack thread sessions (option A, handover 35)
Status: approved
Decided by: CEO
Your answer: "A" (2026-11-19 17:37), to the P-52 draft with options A, B and C
Evidence: deploy/after-loop7/coo-compaction-threads-approved.md; deploy/after-loop7/handover-35-claude-code-vm.md; ops/handover-2026-11-19-claude-code-report-34.md (the error and the health WARN)
Meaning:
- Option A: scripts/ops/coo-compact.sh treats as the COO channel session only the key that starts with agent:coo:slack:channel: and does not contain :thread:. Thread sessions are not compacted. All other rules of APR-0121 stay (window, 10-minute skip, waiting-request skip, one log line, no message text). Two real channel sessions are still an error.
- Live change handover 35 may make: replace the installed coo-compact.sh with the repo copy. No crontab, config, plugin, agent file or gateway change. The proof is the next 05:25 AST cron run; nothing is compacted by hand.
- Options B and C are not chosen. Loop 7 stays closed; the repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: scripts/ops/coo-compact.sh; tests/unit/test_coo_compact.py; deploy/after-loop7/coo-compaction-threads-approved.md; deploy/after-loop7/handover-35-claude-code-vm.md; decisions/PENDING.md (P-52)

## APR-0135 - P-51 goes ahead, step 1 only: a read-only check of what a plugin can see (handover 36)
Status: approved
Decided by: CEO
Your answer: "lets go ahead and implement p-51" (2026-11-20 22:36)
Evidence: decisions/PENDING.md (P-51); research/project-status-and-next-steps-2026-11-20.md; deploy/after-loop7/handover-36-claude-code-vm.md; deploy/loop3/ceo-plugin/design.md (the existing hook-only plugin)
Meaning:
- P-51 (a code-written log of agent-to-agent sends, with no message content) is started. The agreed path has three steps: (1) a read-only check of what an OpenClaw plugin can see; (2) a design and an approval entry that names the COO tool change; (3) a handover that builds and installs it. This entry opens step 1 only.
- Handover 36 may do step 1: read the OpenClaw documentation and plugin SDK, and run a throwaway observe-only probe in a scratch gateway with synthetic data. The probe never writes message text. No live change: no config, plugin, crontab, agent file or gateway restart. Real entries are never read or copied.
- Steps 2 and 3 are NOT approved here. The read-only file tool for the COO, the live plugin and the new log need a new APR entry after the report of handover 36, with the exact design.
- Loop 8 is not approved or started by this entry. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/after-loop7/handover-36-claude-code-vm.md; decisions/PENDING.md (P-51)

## APR-0136 - P-51 option A: a code-written send log in the COO workspace, short masked error text (handover 37)
Status: approved
Decided by: CEO
Your answer: "option a approved. kepp masked text as recommended" (2026-11-21 00:23), to the P-51 design draft with options A, B and C
Evidence: deploy/after-loop7/p51-send-log-design-approved.md (the design, word for word); deploy/after-loop7/handover-37-claude-code-vm.md; ops/handover-2026-11-20-claude-code-report-36.md; ops/p51-h36-2026-11-20/
Meaning:
- Option A is approved: a new hook-only, observe-only plugin (send-log) writes one metadata line per sessions_send (time, from, to, run ID, ok or error with a masked error text of at most 80 characters) and one per CEO message in an agent's own Slack channel (time, agent channel, short hash), in a monthly append-only file in the COO workspace. It never writes message text and never uses before_tool_call.
- The COO is to get a read tool limited to its own workspace (tools.alsoAllow read, tools.fs.workspaceOnly true; no write tool). Staged: handover 37 builds and installs the plugin live, and tests the COO read tool in a scratch gateway only. The COO read tool going live and COO instruction set v1.10.12 (read the log, then ask the agent as v1.10.11 does) each need a later handover; the v1.10.12 wording needs its own APR before it is installed.
- Live changes handover 37 may make: the plugin folder, its one config entry, one gateway restart, and the installed health-check.py. No COO tool or instruction change, no other agent, no crontab change. Tests are synthetic; the regression suite is not run.
- Options B and C are not chosen. The log says when and whether, not what. Loop 7 stays closed and Loop 8 is not started by this entry. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/after-loop7/p51-send-log-design-approved.md; deploy/after-loop7/handover-37-claude-code-vm.md; decisions/PENDING.md (P-51)

## APR-0137 - COO status questions, third wording: read the send log first; COO v1.10.12 and the COO read tool (handover 38)
Status: approved
Decided by: CEO
Your answer: "approved as written" (2026-11-21 01:51), about the COO v1.10.12 wording drafted after handover 37
Evidence: deploy/after-loop7/coo-status-wording-v11012-approved.md (the wording, word for word); deploy/after-loop7/handover-38-claude-code-vm.md; ops/handover-2026-11-21-claude-code-report-37.md; ops/p51-h37-2026-11-21/
Meaning:
- The wording in deploy/after-loop7/coo-status-wording-v11012-approved.md is APPROVED as written: COO instruction set v1.10.12 replaces the v1.10.11 status rule in place. For a status question the COO first reads the current month's send log in its own state folder, then sends the agent the one question of v1.10.11 (read your own state files and say what was last logged for the CEO), relays the answer with the agent, date and run ID, and never writes a file path or file name.
- The COO read tool is installed live with this handover, as staged in APR-0136: tools.alsoAllow read and tools.fs.workspaceOnly true for the COO only; no write, edit or exec tool is added.
- Live changes handover 38 may make: the COO instruction file, those two COO config keys, one gateway restart, and the installed health-check.py. No other agent, no crontab, no plugin file change. Tests use synthetic items only and never touch the CEO's real entries; the regression suite is not run.
- This is still a behaviour rule and can be ignored by an agent. The log holds no message text, so what was said still comes from the agent. P-50 item 2 (replies in a thread without a mention) is not part of this entry.
- Loop 7 stays closed and Loop 8 is not started by this entry. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/after-loop7/coo-status-wording-v11012-approved.md; deploy/after-loop7/handover-38-claude-code-vm.md; agent-files/executive/coo/AGENTS.md; decisions/PENDING.md (P-50, P-51)

## APR-0138 - Health check: the COO tools-policy log line no longer counts as a WARN (option A, handover 39)
Status: approved
Decided by: CEO
Your answer: "a" (2026-11-21 15:34), to the health WARN draft with options A, B and C
Evidence: deploy/after-loop7/health-coo-warn-approved.md; deploy/after-loop7/handover-39-claude-code-vm.md; ops/handover-2026-11-21-claude-code-report-38.md
Meaning:
- Option A: the health check rule "tools policy: profile" skips gateway log lines that name agent coo, because the COO is read-only on purpose (APR-0137). Lines for every other agent still count as WARN, so the 2026-10-22 failure is still caught for the chiefs that need write tools.
- Live change handover 39 may make: the installed health-check.py only. No config, agent, plugin, crontab or restart. The handover also repeats the nothing-exists test with an invented topic and looks read-only at the stray file ~/lifeos-ro/0 (size, git status, no content, no deletion).
- Options B and C are not chosen. The COO keeps no write or edit tool. Loop 7 stays closed and Loop 8 is not started by this entry. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop1/health-check.py; tests/unit/test_health_check_loop7.py; deploy/after-loop7/health-coo-warn-approved.md; deploy/after-loop7/handover-39-claude-code-vm.md

## APR-0139 - P-50 item 2: thread follow-ups without an @mention, option A; step 1 only (handover 40)
Status: approved
Decided by: CEO
Your answer: "P-50: A" (2026-11-21 17:10), to the P-50 item 2 draft with options A, B and C
Evidence: deploy/after-loop7/p50-thread-replies-approved.md; deploy/after-loop7/handover-40-claude-code-vm.md; decisions/PENDING.md (P-50)
Meaning:
- Intent: once an agent has replied in a thread, your next messages in that thread need no @mention; a new top-level channel message still needs one; all five agents behave the same. Options B and C are not chosen.
- This entry opens step 1 only: handover 40 reads the documentation, the live values of the mention and thread keys (values only, never tokens or IDs), and gateway log counts, and reports whether option A can be reached by configuration alone. No live change: no config edit, no restart.
- The configuration change itself replaces the mention rule of APR-0063 for threads and needs its own APR after the report, with the exact keys, the live check you will do and the rollback. If option A cannot be reached by configuration alone, we report it and stop.
- Loop 7 stays closed. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/after-loop7/p50-thread-replies-approved.md; deploy/after-loop7/handover-40-claude-code-vm.md; decisions/PENDING.md (P-50)

## APR-0140 - Loop 8 "make growth cheap": scope approved as written
Status: approved
Decided by: CEO
Your answer: "Loop 8: approved as written" (2026-11-21 17:10), to the Loop 8 scope draft
Evidence: deploy/loop8/loop8-scope-approved.md (the scope, word for word); research/project-status-and-next-steps-2026-11-20.md; deploy/loop8/definition-of-done-draft.md
Meaning:
- Loop 8 is open with the scope in deploy/loop8/loop8-scope-approved.md: (1) a definition of done; (2) one generic topic rule for the CHO, CFO and CLO; (3) proof with synthetic topics, then your real topics typed in Slack and scored in the request log; (4) a written chief recipe in design/agent-lifecycle.md; (5) a review at 20 scored requests that revisits P-49 with numbers.
- Not in Loop 8: new chiefs, helper bots, trimming the five system chiefs (Loop 9), wiring the privacy gate (Loop 9), a real Google calendar, a single-agent migration, and any change to routing, the delete gate, the send log or the plugins.
- Each piece that changes an instruction or config (the topic rule wording, its live install) needs its own APR and a numbered handover. The definition of done needs your approval of its own text. Real data rules stay: synthetic tests first, no reset, no regression suite, nothing real copied into the repo.
- P-49 (Fable's single-agent option) stays open and is reviewed at step 5. P-50 item 2 is decided separately (APR-0139).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop8/loop8-scope-approved.md; deploy/loop8/definition-of-done-draft.md; decisions/PENDING.md (P-54)

## APR-0141 - Loop 8 step 1: the definition of done, approved as written
Status: approved
Decided by: CEO
Your answer: "approve a written" (2026-11-21 17:26), about the definition of done draft
Evidence: deploy/loop8/definition-of-done-approved.md (the text, word for word); ops/real-request-log.md; ops/success-metrics.md
Meaning:
- The text in deploy/loop8/definition-of-done-approved.md is adopted as the definition of done: the scope (five live chiefs; a new topic needs no handover; a new chief takes one handover), quality (at least 18 of the last 20 real requests pass; every failure recorded; zero wrong deletes; status questions answered for items typed in an agent's channel), safety (the four preconditions of ops/success-metrics.md: gate wired and blocking, kill switch drilled, full-state restore drilled, identity-and-access contract accepted), operations (health with no FAIL and no unexplained WARN, weekly backup, cost limits, APR and handover for every change) and what happens when it is done (stop opening loops, a monthly review, the one-time P-49 review after 20 scored requests).
- Where the document shows a "today" value, that value is a status note, not part of the definition. The numbers (18 of 20, the cost limits) may be changed by a new APR entry.
- This is not an instruction to any agent and changes nothing on the VM. The topic rule wording is the next step of Loop 8 (draft deploy/loop8/topic-rule-draft.md) and needs its own approval.
- Loop 8 stays open under APR-0140. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop8/definition-of-done-approved.md; deploy/loop8/loop8-scope-approved.md; decisions/PENDING.md (P-54)

## APR-0142 - Loop 8 step 2: the topic rule for the CHO, CFO and CLO, approved as written (handover 41)
Status: approved
Decided by: CEO
Your answer: "approved as written for the draft topic before" (2026-11-22 02:13), about the topic rule draft
Evidence: deploy/loop8/topic-rule-approved.md (the wording, word for word); deploy/loop8/handover-41-claude-code-vm.md; deploy/loop8/loop8-scope-approved.md; ops/real-request-log.md
Meaning:
- The wording in deploy/loop8/topic-rule-approved.md is APPROVED as written for the CHO (v1.10), CFO (v1.12) and CLO (v1.2): when you ask a chief to track something new in its own domain, it proposes a file name and columns with one example line, asks once, then creates the file and one line in state/topics.md, and appends only (run ID and event ID on every entry, the usual one-line post, no calendar entry unless you ask). It never asks for or writes passwords or account numbers, and a topic from another chief's domain is declined with the chief named. The CLO first Role line is widened as written. Pets, trips, hobbies, home projects and e-commerce orders default to the CLO; you can name another owner when you ask.
- Live changes handover 41 may make: the three chiefs' instruction files, a topic index file (state/topics.md, file names only) in each of the three workspaces, the installed health-check.py (version lines and a topic-index check), and one gateway restart. No config, COO, CoS, crontab or plugin change. Tests use synthetic topics (test-houseplants, test-water-intake, test-gift-fund) and never read, copy or change your real entries; their files stay (append-only); the regression suite is not run.
- This is a behaviour rule and can be ignored by a chief; the request log is the check. Real topics (nutrition, dogs, orders, trips) are asked by you in Slack afterwards and scored; no handover per topic. Nutrition is real health data while the privacy gate only watches; you decide when to start it.
- Loop 8 stays open under APR-0140. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop8/topic-rule-approved.md; deploy/loop8/handover-41-claude-code-vm.md; agent-files/department/cho/AGENTS.md; agent-files/department/cfo/AGENTS.md; agent-files/department/clo/AGENTS.md; decisions/PENDING.md (P-54)

## APR-0143 - P-50 item 2: requireMentionInBotThreads false for the five Slack accounts (handover 42)
Status: approved
Decided by: CEO
Your answer: "approved" to record the requireMentionInBotThreads = false change for all five agents (2026-11-22 02:29)
Evidence: ops/handover-2026-11-22-claude-code-report-40.md; ops/slack-h40-2026-11-22/ (docs quotes, the gateway source check, the validate results, the thread test log); deploy/after-loop7/handover-42-claude-code-vm.md; APR-0139
Meaning:
- The config key channels.slack.accounts.<id>.requireMentionInBotThreads is set to false for coo, cho, cos, cfo and clo. In a Slack thread whose first message the agent sent, your replies need no @mention. Top-level channel messages still need a mention; direct messages are unaffected; a thread under one of your own messages keeps the normal policy. This replaces the mention rule of APR-0063 for those bot threads only.
- Live changes handover 42 may make: these five config keys (config backed up first, key-path diff shows only these five), one gateway restart, and the installed health-check.py (one new line). No agent file, plugin, crontab or other key. A live thread test with you present follows (COO channel). The other four Slack apps still subscribe only to app_mention; you add message.channels and message.groups to each and reinstall when you choose, and the same test is then run per agent.
- The repo records the key in the rebuild template and the guide for new agents (guides/slack-new-agent-app.md). The mention rule for top-level messages stays.
- P-50 item 2 is closed only after the live test result is recorded. Loop 7 stays closed. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: the Slack account entries in the live config (five keys); deploy/after-loop7/handover-42-claude-code-vm.md; guides/slack-new-agent-app.md; deploy/loop1/health-check.py; decisions/PENDING.md (P-50)

## APR-0144 - Loop 8 step 3: the domain rule for the CHO, CFO and CLO, and the CFO savings sentence (handover 43)
Status: approved
Decided by: CEO
Your answer: "approved as written. A" (2026-11-25 02:38)
Evidence: deploy/loop8/domain-rule-approved.md; ops/handover-2026-11-22-claude-code-report-41.md (the other-chief test failed in all three chiefs; the CFO treated a gift fund as an investment); APR-0142
Meaning:
- The CHO, CFO and CLO each get one new last rule, Domains, that says who holds what (CHO health, sleep and nutrition; CFO money, budgets, investments and savings; CLO everything else personal; CoS the calendar). A chief asked to track a topic outside its domain names the right chief in one sentence and writes nothing.
- Option A: the CFO also gets one sentence that money set aside for a purpose (a gift fund, a trip fund) is a saving with its own topic file, not an investment.
- Versions: CHO v1.10 to v1.11, CFO v1.12 to v1.13, CLO v1.2 to v1.3. The CoS and COO files do not change. Nothing else in any file changes. The approved topic rule (APR-0142) and the investments rule (APR-0126) stay.
- Live changes handover 43 may make: the three instruction files (gateway stopped, backup, one restart) and the installed health-check.py. Synthetic tests only; no config, plugin, crontab or calendar change. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: agent-files/department/cho, cfo and clo AGENTS.md; deploy/loop8/domain-rule-approved.md; deploy/after-loop7/handover-43-claude-code-vm.md; deploy/loop1/health-check.py

## APR-0145 - P-49: keep the five agents for now and test the cross-agent path with eight real requests (option A)
Status: approved
Decided by: CEO
Your answer: "option A is approved" (2026-12-06 00:26)
Evidence: research/p49-review-2026-12-01.md; ops/real-request-log.md (21 scored); research/architecture-review-2026-11-14.md; APR-0140; APR-0141
Meaning:
- The five-agent design stays as it is. Nothing is built, installed or changed on the VM.
- Over the next stretch of ordinary use you send eight real requests that cross agents (four compound, two status, two two-domain) to the COO's channel, and the planning chat scores them in the request log (rows 22 onward). The plan is deploy/loop8/p49-test-plan-approved.md.
- The trigger is fixed in advance: three or more boundary failures in the eight lead to a drafted single-agent prototype (option B) for you to approve; zero or one lead to a drafted closing of P-49 as "keep five agents"; two are decided with you after reading them.
- P-49 stays open until then. Option B and option C (switch now) are not approved.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: decisions/PENDING.md (P-49); deploy/loop8/p49-test-plan-approved.md; ops/real-request-log.md

## APR-0146 - P-56: calendar entries are non-blocking by default; "blocking" when the CEO says so (handover 44)
Status: approved
Decided by: CEO
Your answer: "approved but i want all events to be non blocking now, and an event that i want to be blocking i should say it explicitly" (2026-12-06 02:09)
Evidence: deploy/loop8/p56-nonblocking-approved.md (replaces the draft deploy/loop8/p56-nonblocking-draft.md); ops/real-request-log.md rows 30 and 34; APR-0092; APR-0032
Meaning:
- Every calendar entry is non-blocking by default. Only an entry the CEO's own words call blocking or busy blocks its time; an entry added later that overlaps it gets a conflict and the nearest free slot, as today. Whole-day and multi-day entries are allowed.
- The CoS instructions change from v1.10.2 to v1.11 (one sentence of the Overlaps rule and one new rule). The push job writes the free or busy flag (free by default, busy for block=busy) and all-day dates; this widens APR-0032 (only title, start and end went to Google) by those two things.
- Live changes handover 44 may make: the CoS instruction file (gateway stopped, backup, one restart), the push job scripts and the installed health-check.py. TEST calendar only, synthetic test entries only, no delete, no change to existing journal lines or Google events. The real calendar stays unauthorized. The repo stays public (APR-0114).
- Not decided here: whether existing events in Google (all busy today) are set to free (a separate choice); the reverse question for flights and visits; whether health and finance entries stay blocking. Today they follow the default (non-blocking).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: agent-files/executive/cos/AGENTS.md; scripts/gcal/; deploy/loop8/p56-nonblocking-approved.md; deploy/after-loop7/handover-44-claude-code-vm.md; deploy/loop1/health-check.py; decisions/PENDING.md (P-56)

## APR-0147 - A currency rule for all five agents: no currency means DOP (handover 45)
Status: approved
Decided by: CEO
Your answer: "A approved as written" (2026-12-06 02:16)
Evidence: deploy/loop8/currency-rule-approved.md; the CLO and CFO replies of 2026-12-06 02:12 (the rule was kept only in a Slack thread); ops/real-request-log.md row 28
Meaning:
- One new last rule in the COO, CoS, CHO, CFO and CLO instruction files: an amount with no currency is DOP, and an amount written without a currency gets DOP written next to it. An amount that states a currency keeps it.
- Versions: COO v1.10.12 to v1.10.13, CHO v1.11 to v1.12, CFO v1.13 to v1.14, CLO v1.3 to v1.4, CoS v1.11 to v1.11.1 (after handover 44; if the CoS is still on v1.10.2 it is done later).
- Live changes handover 45 may make: the five instruction files (gateway stopped, backups, one restart) and the installed health-check.py. Synthetic tests only; no config, plugin, crontab, push job or calendar change. Old lines are never edited; entries stored without a currency stay as they are until the CEO says what they were. The repo stays public (APR-0114).
- Not decided here: the general standing-preferences file for the agents (later option); P-55 (the real profile in USER.md) stays open.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: agent-files/executive/coo and cos, agent-files/department/cho, cfo and clo AGENTS.md; deploy/loop8/currency-rule-approved.md; deploy/after-loop7/handover-45-claude-code-vm.md; deploy/loop1/health-check.py

## APR-0148 - Purchases reach the CFO (P-57, handover 46)
Status: approved
Decided by: CEO
Your answer: "approved as written" (2026-12-06 16:38), which takes the recommended answer to each of the three choices: the CFO records planned purchases as planned lines (not counted as spending), the CHO is included, every purchase with an amount is reported.
Evidence: deploy/loop8/p57-purchase-rule-approved.md (exact wording); ops/real-request-log.md rows 24, 29, 38, 39
Meaning:
- One new last rule in the CLO, CHO, COO and CFO instruction files: a chief records a purchase in its own file and sends the COO one PURCHASE message; the COO forwards one to the CFO per event ID and adds one line to its answer; the CFO appends one line to state/budget.md. Planned lines are not spending. Old lines are never edited.
- Versions: CLO v1.4 to v1.5, CHO v1.12 to v1.13, COO v1.10.13 to v1.10.14, CFO v1.14 to v1.15. The CoS does not change (v1.11.1).
- Live changes handover 46 may make: the four instruction files (gateway stopped, backups, one restart) and the installed health-check.py. Synthetic tests only (names test-); no config, allow-list, plugin, crontab, push job or calendar change. Old purchases are not sent to the CFO afterwards. The repo stays public (APR-0114).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: agent-files/department/clo, cho and cfo and agent-files/executive/coo AGENTS.md; deploy/loop8/p57-purchase-rule-approved.md; deploy/after-loop7/handover-46-claude-code-vm.md; deploy/loop1/health-check.py

## APR-0149 - Existing calendar events become non-blocking (handover 47)
Status: approved
Decided by: CEO
Your answer: "update the current calendar events and make them non blocking" (2026-12-06 16:38)
Evidence: deploy/after-loop7/handover-47-claude-code-vm.md; APR-0146 (new entries are non-blocking by default; existing events kept their flag); ops/real-request-log.md rows 30 and 34
Meaning:
- Every event already in the TEST calendar whose journal entry does not carry block=busy gets the Google flag free (transparent). Only the flag changes: never a title, time, description or date; no event is created or deleted; an event without the push job's hidden key is only counted. An entry that carries block=busy stays busy.
- Live change handover 47 may make: the pull (new job code), one run of the new reconcile command against the TEST calendar with the sync cron line paused and put back. No agent, gateway, config or instruction change.
- Not decided here: the delete of the six January 2027 test events (needs its own CEO approval, APR-0100); a vacation or trip request still has to be sent to the CoS again, because nothing re-sends an earlier refused request.
Closes: the open question "update the existing Google events to free" of APR-0146
Changeable: yes. A change is a new APR entry.
Applies to: scripts/gcal/gcal_sync.py and its tests; deploy/after-loop7/handover-47-claude-code-vm.md

## APR-0150 - Amends APR-0148: the COO sends PURCHASE once per event ID and status (handover 46)
Status: approved
Decided by: CEO
Your answer: "yes" (2026-12-07 21:11) to the proposed change after Claude Code's scratch run of handover 46 (scenario C failed)
Evidence: deploy/loop8/p57-purchase-rule-approved.md (amended); handover 46 scratch run, scenario C
Meaning:
- In the COO purchase rule, "Send it once per event ID." becomes "Send it once per event ID and status; a paid message that carries the event ID of a planned purchase is new and is sent." Planned and paid for the same event ID are two hand-offs, each sent once; a repeat of the same status is still dropped.
- Nothing else in APR-0148 changes (CLO, CHO and CFO wording, versions, limits). Nothing was installed before this amendment; handover 46 installs the amended wording.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop8/p57-purchase-rule-approved.md; agent-files/executive/coo AGENTS.md (via handover 46)

## APR-0151 - Amends APR-0148: the CLO and CHO purchase rule names the COO session key (handover 46)
Status: approved
Decided by: CEO
Your answer: "yes" (2026-12-08 04:37) to the proposed change after Claude Code's scratch run of handover 46 after APR-0150 (scenario C still failed)
Evidence: deploy/loop8/p57-purchase-rule-approved.md (amended); handover 46 scratch run
Meaning:
- In the CLO and CHO purchase rule, "send the COO one sessions_send message that starts with PURCHASE" becomes "send the COO one sessions_send message (sessionKey agent:coo:main) that starts with PURCHASE". The key is a fixed routing name, not personal data.
- Nothing else in APR-0148 or APR-0150 changes. The CHO is retested with the new words in scratch before the live install. Nothing is installed yet. The "who owns the item" column (the CFO wrote the persona name) is left for after P-57 is live.
- Timing: the live install waits until after the 05:25 to 05:40 compaction (no restart 03:30 to 05:10).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop8/p57-purchase-rule-approved.md; agent-files/department/clo and cho AGENTS.md (via handover 46)

## APR-0152 - Handover 47: the reconcile may also free ordinary TEST calendar events (option 2, --include-titled)
Status: approved
Decided by: CEO
Your answer: "option 2 approved" (2026-12-09 20:02), after Claude Code's read-only count of the TEST calendar (27 events: 11 carry the push job's hidden key, 10 of them busy; 16 ordinary events carry none, 13 of them busy)
Evidence: ops/handover-2026-12-09-claude-code-report-47.md; ops/loop8-h47-2026-12-09/ (counts only); APR-0149
Meaning:
- The one-time reconcile (scripts/gcal/gcal_sync.py --reconcile-flags --apply --include-titled) may also change the free or busy flag of an event that carries no hidden key, but only when its title is exactly the journal entry's, it is one single event, and its start and end are exactly the entry's. Only the flag changes (through the push job's own update path); a title, time, description, place or date never changes; nothing is created or deleted. Any other event without the key is only counted.
- The wanted flag follows the CoS's written line: busy only when it carries block=busy, otherwise free. This corrects the handover text, which read the pushed line.
- Scope: the TEST calendar, one live run by handover 47 part 2 (dry run first, the sync cron line paused and put back, changed IDs kept on the VM only). The option stays off by default; later use needs a new APR.
- Not decided here: deleting the six January 2027 test events (APR-0100 approval needed); a refused vacation request still has to be sent again.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: scripts/gcal/gcal_sync.py, tests/unit/test_gcal_reconcile_flags.py, guides/calendar-sync-job.md; deploy/after-loop7/handover-47-claude-code-vm.md (part 2, live)

## APR-0153 - Fix the known defects before the next measurement (P-59, handover 48); the three change classes
Status: approved
Decided by: CEO
Your answer: "1. Replace the invented persona in all five USER.md files with a neutral file (recommended); 2. leave them and rely on the rule yes; 3. yes; 4. yes; 5. yes" (2026-12-10 23:18), to the five choices of deploy/loop8/defect-fix-draft.md
Evidence: deploy/loop8/p59-defect-fix-approved.md (exact wording); three outside reviews of 2026-12-10; ops/handover-2026-12-09-claude-code-report-46.md (P-58); ops/real-request-log.md
Meaning:
- Handover 48 installs, in the COO, CoS, CHO, CFO and CLO files: one "real data" rule that replaces the stale "synthetic" lines (APR-0052); a neutral USER.md in all five; the owner wording of the purchase rules (the owning chief, never a person's name); the P-58 candidate wording in the CFO purchase rule (found and tested in scratch first; if it does not work, the CEO is asked once more before it goes live); a test-items rule in the COO, CHO, CFO and CLO files; and the purchase landing check in the health check (counts only). Versions: COO v1.10.15, CoS v1.11.2, CHO v1.14, CFO v1.16, CLO v1.6. One gateway restart. No config, allow-list, plugin, crontab or push job change.
- Old test lines in the real files stay as they are (append-only); the test-items rule keeps them out of totals and answers.
- The three change classes of ops/change-classes.md are adopted from the next change on.
- Handover 49 (a scratch-only experiment: one main agent that calls the specialists and gets their results back, compared with today's peer messages) is approved in principle and is written after handover 48 is live; it makes no live change and no architecture decision.
- The freeze holds: no new topics and no new rules except fixes until the next 20 real requests (at least 8 across agents, scored on checked state) are scored after handover 48 is live.
Closes: P-58 (when handover 48 is live and the report is recorded)
Changeable: yes. A change is a new APR entry.
Applies to: agent-files (the five AGENTS.md and USER.md); deploy/loop8/p59-defect-fix-approved.md; deploy/after-loop7/handover-48-claude-code-vm.md; deploy/loop1/health-check.py; ops/change-classes.md

## APR-0154 - Class 1 follow-up to P-58: one sentence in the CFO purchase rule (handover 48b)
Status: approved
Decided by: CEO
Your answer: "go ahead install alternative 1 as a Class 1 follow-up" (2026-12-11 01:18)
Evidence: ops/handover-2026-12-11-claude-code-report-48.md and ops/loop8-h48-2026-12-10/finding-P58.md (the approved sentence: 2 of 16 hand-offs with the false failure in scratch, 0 in the live runs; alternative 1: 0 of 9 in scratch)
Meaning:
- In the CFO purchase rule the sentence "Answer in your normal reply; do not use sessions_send to answer the COO." becomes "Your reply to the PURCHASE message is your normal reply; never use sessions_send to the COO to confirm, answer or report on it." The CFO version becomes v1.17. Nothing else changes.
- Handover 48b installs it (scratch test of at least 12 hand-offs first; if more than 1 in 12 shows the error, nothing is installed). One gateway restart. This is installed before measurement batch 1 starts, so the system stays fixed during the 20 requests.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: agent-files/department/cfo/AGENTS.md; deploy/after-loop7/handover-48b-claude-code-vm.md; deploy/loop8/loop8-cfo-reply-upgrade.sh

## APR-0155 - P-60: test-items wording, CFO grocery line, repair of two older lines (handover 50)
Status: approved
Decided by: CEO
Your answer: "1. done 2. restore it exactly from backup as recommended 3. yes yes" (2026-12-11 23:11), to the choices of deploy/loop8/p60-defect-fix-draft.md
Evidence: ops/real-request-log.md rows 40 to 59; deploy/loop8/p60-defect-fix-approved.md (exact wording); ops/measurement-batch-1.md
Meaning:
- The Test items rule in the COO, CHO, CFO and CLO becomes: record a test- item like any other when the CEO tells you about it; leave it out of totals, lists and answers unless the CEO asks for test items by name; never edit or delete it. Versions COO v1.10.16, CHO v1.15, CFO v1.18, CLO v1.7.
- CFO file line 5: a grocery budget change is a NEW appended line; the old line is never edited.
- Claude Code restores the CFO weekly grocery line to its exact text before 2026-12-11 22:41 (from git history or a backup) and appends one line saying so; it checks what changed in the CHO workout tracker at 22:37 and restores an older real line only if one changed. If the old text cannot be established exactly, it stops and asks.
- Scratch tests (at least 14 runs) come first. If 2 or more fail, or an old line is edited, nothing is installed and the CEO is asked. One gateway restart.
- Batch 1b (the six unscored requests and the failed one, with the test item named) follows once handover 50 is live. Handover 49 waits for it. The freeze on new topics holds.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: agent-files (COO, CHO, CFO, CLO AGENTS.md); deploy/loop8/p60-defect-fix-approved.md; deploy/after-loop7/handover-50-claude-code-vm.md; deploy/loop1/health-check.py

## APR-0156 - P-61: the CFO counts "already handled" per event ID and status (handover 51)
Status: approved
Decided by: CEO
Your answer: "yes" (2026-12-12 23:47), to the sentence and the handover described by the planning chat
Evidence: ops/handover-2026-12-12-claude-code-report-50-gap1.md; ops/handover-2026-12-12-claude-code-report-50.md (gap 1 live, 2 of 2); deploy/loop8/p61-cfo-paid-per-status-approved.md (exact wording)
Meaning:
- In the CFO Purchases rule the "already handled" check (ADR-0018) counts per event ID and status: a PURCHASE marked paid is new even when its event ID is the one of a planned line already written; it is skipped only if a line with the same event ID and the same status exists. CFO v1.19. The COO, CHO, CLO and CoS files do not change.
- Handover 51 scratch-tests it first (forced condition, retry check, normal chain, order edge) and installs only if the targets are met; one gateway restart. If the tested wording must change, the CEO is asked once more.
- Measurement batch 1b waits until this is live or decided. Handover 49 waits for batch 1b. The freeze on new topics and rules holds.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: agent-files/department/cfo/AGENTS.md; deploy/loop8/p61-cfo-paid-per-status-approved.md; deploy/after-loop7/handover-51-claude-code-vm.md; deploy/loop8/loop8-cfo-paid-upgrade.sh

## APR-0157 - P-62: the COO's send call names its fields (handover 53); batch 1b recorded
Status: approved
Decided by: CEO
Your answer: "go with 1 and 3 as recommend" (2026-12-25 01:19), to the choices after batch 1b (1: one more wording fix; 3: draft option D)
Evidence: ops/measurement-batch-1b.md; ops/real-request-log.md rows 60 to 67; Claude Code's batch 1b state check and its answers of 2026-12-25 (the COO sends: 44 in 30 days; two queued with mode notify); deploy/loop8/p62-coo-send-call-approved.md (exact wording)
Meaning:
- The COO file gets a Send call rule: every sessions_send to another agent uses sessionKey agent:<id>:main, mode followup, timeoutSeconds 240; never notify, resume or watch; a failed or queued call is resent once. COO v1.10.17. The chiefs' files and the CoS file do not change.
- Handover 53 scratch-tests it first and installs only if the targets are met; one gateway restart; then three live plan-paid-spent triples with new test- names. If the tested wording must change, the CEO is asked once more.
- Option D (agents stay as the interface, code does the hand-offs) is drafted for the CEO to compare with option B; that draft is a proposal only and changes nothing live (Class 3 if it is ever approved).
- Handover 49 and the option B draft wait for the CEO's decision after handover 53. The freeze on new topics and rules holds.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: agent-files/executive/coo/AGENTS.md; deploy/loop8/p62-coo-send-call-approved.md; deploy/after-loop7/handover-53-claude-code-vm.md; deploy/loop8/loop8-coo-send-upgrade.sh; deploy/loop1/health-check.py

## APR-0158 - One general bus, scratch build (handover 54); open reading between the CEO's agents
Status: approved
Decided by: CEO
Your answer: "i think I approve the one general bus ... i think is ok that any agent can look at the bus, that no problem, we can lift the privacy restrictions if any" (2026-12-25 01:59); "I approve fro a scratch build as recommended." (2026-12-25 03:12), to the design in design/event-bus.md
Evidence: design/event-bus.md; ops/real-request-log.md rows 40 to 67; ADR-0018 (a file event bus with a code dispatcher was the Loop 2 target and was never built)
Meaning:
- Claude Code builds and tests one general bus in scratch: agents publish structured events, code stores, delivers and writes them. Nothing live changes under this approval.
- In the bus design any agent may read any event. Writing stays controlled per record type (design section 6). Deletes, the real calendar, secrets and the public-repo rule are unchanged. An agent with web access does not get open reading of the bus.
- For the scratch build the COO is the front door and code is the dispatcher. APR-0009, ADR-0016 and contracts/identity-access.yaml stay in force for the live system until a live approval changes them.
- Pass marks are in handover 54. If Step 0 or the pass marks fail, the single-agent option goes back to the CEO. Going live is a separate Class 3 approval per event type.
- Wording fixes for hand-offs stop after handover 53. Handover 49 is replaced by handover 54.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: design/event-bus.md; deploy/after-loop7/handover-54-claude-code-vm.md

## APR-0159 - Health and finance data may go to the cloud model for now
Status: approved
Decided by: CEO
Your answer: "I accept that health and finance data go to cloud model for now, we review this later when everything works." (2026-12-25 03:12)
Evidence: contracts/policy/privacy.yaml (high privacy: cloud denied); ADR-0003; the gate is in shadow mode and blocks nothing; the five agents run on a cloud model (APR-0052, APR-0073)
Meaning:
- A temporary exception to the high-privacy rule of ADR-0003 and contracts/policy/privacy.yaml, for health and finance data in the CEO's own agents on their current cloud model provider. The rule itself is not deleted and the policy file keeps its values.
- It does not cover passwords, card or account numbers, the public repo, handover packages, or any other provider or service.
- Review: when the agents work reliably (the bus decision is the first checkpoint).
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: decisions/adr/ADR-0003-privacy-gate-in-code.md; contracts/policy/privacy.yaml (values unchanged)

## APR-0160 - P-62 final wording live (handover 53); the night window no longer applies to scratch runs
Status: approved
Decided by: CEO
Your answer: given in the Claude Code session at about 03:40 on 2026-12-25, on the wording Claude Code showed at 03:38 and the planning chat recommended; the planning chat did not see the exact words. The CEO then sent the finished package (18:07).
Evidence: ops/handover-2026-12-25-claude-code-report-53.md; ops/loop8-h53-2026-12-25/; deploy/loop8/p62-coo-send-call-approved.md (final wording)
Meaning:
- The final wording replaces the last sentence approved in APR-0157: resend only if no reply came; each purchase goes to the CFO once per item and status in a conversation; the COO tells a chief not to send PURCHASE when the COO already told the CFO. COO v1.10.17.
- Known limit accepted until the bus is live: a real second purchase of the same item and status may not reach the CFO.
- The 03:30 to 05:10 window was lifted by the CEO for this install. It does not apply to scratch gateways, which are separate from the live one. For live work: no agent run in progress at the 04:00 session reset or during the 05:25 to 05:40 compaction.
- No more wording fixes for hand-offs. The next step is handover 54.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: agent-files/executive/coo/AGENTS.md; deploy/loop8/p62-coo-send-call-approved.md; deploy/loop1/health-check.py; deploy/after-loop7/handover-54-claude-code-vm.md

## APR-0161 - One-hour default for an appointment without an end time; phone alerts for Claude Code
Status: approved
Decided by: CEO
Your answer: "yes 1 hour is default" (2026-12-25 21:54); "if the agents needs my atention we need to tell ccode to tell me by sending me an alert" (2026-12-26 00:36)
Evidence: ops/handover-2026-12-26-claude-code-report-55.md (request 37); deploy/after-loop7/handover-56-claude-code-vm.md
Meaning:
- On the bus an appointment with a start and no end gets one hour, and the answer says so. The live CoS rule changes only when calendar moves to the bus.
- Claude Code may send the CEO phone alerts through WirePusher when it needs him, stops or finishes. Generic text only: never real data, item names, amounts, IDs or keys. The WirePusher ID stays on the VM, never in the repo or a package.
- Alerts from the live system (a failed or missing bus line, a billing or login error) come with handover 56 Part 2 and need the CEO's "install 56".
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop8/bus-plugin/; deploy/after-loop7/handover-56-claude-code-vm.md

## APR-0162 - Purchases on the bus, live (bus step 1, handover 56 Part 2)
Status: approved
Decided by: CEO
Your answer: takes effect only when the CEO writes "install 56" to Claude Code; running this script records the terms, not the start. Without "install 56" nothing is installed.
Evidence: ops/handover-2026-12-26-claude-code-report-56-part1.md with its review; ops/loop8-h56-2026-12-26/; design/event-bus.md
Meaning:
- Purchases (planned, paid, corrected, refunded) told to the COO, CHO, CFO or CLO go through the bus: code writes the owner line and the CFO line. The old Purchases (P-57) rules and the purchase sentences of the COO's Send call rule (P-62) leave. Everything else stays the old way. The CoS does not change.
- For purchases, code is the dispatcher (APR-0009 stays for the rest). Any of the four agents may read any purchase event.
- The three bus tools are added to those four agents; the bus store is in ~/loop1/bus and in the weekly backup; the health check watches it.
- Generic phone alerts from the live system: a failed or missing bus line, and a billing or login error (at most one an hour).
- Claude Code rolls back at once if a purchase line is missing or double, an older line changed, the health check shows a FAIL it cannot explain from the test, or an agent stops answering.
- Accepted: the old-way comparison mark was missed (27 of 30 against 29 of 30) for reasons outside this step. Known limit: two identical purchases sent before the first answer count as one, and the agent says so.
Closes: none
Changeable: yes. A change is a new APR entry.
Applies to: deploy/loop8/bus-plugin/; deploy/loop8/bus-step1/; deploy/loop1/health-check.py; scripts/ops/backup-weekly.sh; scripts/ops/gateway-error-alert.sh; deploy/after-loop7/handover-56-claude-code-vm.md
