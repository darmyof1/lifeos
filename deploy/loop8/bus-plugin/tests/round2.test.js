import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { setup, lines } from "./helpers.js";
import { validatePublish } from "../src/validate.js";
import { toolPolicy } from "../src/policy.js";

const buy = (o = {}) => ({ type: "purchase.recorded", item: "blue cushion", status: "paid", amount: 470, currency: "DOP", owner: "clo", ...o });
const cal = (o = {}) => ({ type: "calendar.requested", title: "dentist", start: "2027-01-12 10:00", end: "2027-01-12 11:00", ...o });
const K = (a, s = "x") => ({ sessionKey: `agent:${a}:slack:channel:${s}` });

// 1. message ID made by the host
test("1 host message ID: two messages in the same minute are two purchases; a retry of one message is one", async () => {
  const t = setup();
  t.store.recordInbound(K("clo").sessionKey, "m1");
  const a = await t.bus.publish("clo", buy({ request_id: "clo-20261225-1900" }), K("clo"));
  const retry = await t.bus.publish("clo", buy({ request_id: "clo-20261225-1901" }), K("clo"));
  assert.equal(retry.duplicate, true); assert.equal(retry.event_id, a.event_id);
  t.store.recordInbound(K("clo").sessionKey, "m2");
  const b = await t.bus.publish("clo", buy({ request_id: "clo-20261225-1900" }), K("clo"));
  assert.notEqual(b.event_id, a.event_id); assert.equal(lines(t.read("cfo", "budget.md"), "blue cushion").length, 2);
});
test("1 a woken agent inherits the request of the event that woke it", async () => {
  const t = setup(); t.store.recordInbound(K("coo").sessionKey, "m7");
  const q = await t.bus.publish("coo", { type: "question.asked", to: "cho", question: "plan?" }, K("coo"));
  const ev = t.store.get(q.event_id); assert.equal(ev.request_id, "msg:m7");
  const w = await t.bus.publish("cho", { type: "record.logged", owner: "cho", item: "meal plan", note: "x" }, { sessionKey: `agent:cho:bus:${q.event_id}:1` });
  assert.equal(t.store.get(w.event_id).request_id, "msg:m7");
});
test("1 without a host ID the agent ID plus amount decides; a different amount is a different purchase", async () => {
  const t = setup();
  const a = await t.bus.publish("clo", buy({ request_id: "r1" })); const b = await t.bus.publish("clo", buy({ request_id: "r1", amount: 480 }));
  assert.notEqual(a.event_id, b.event_id);
});
// 2. new:true
test("2 new:true makes a second purchase even with the same request ID and amount", async () => {
  const t = setup();
  const a = await t.bus.publish("clo", buy({ request_id: "r1" })); const b = await t.bus.publish("clo", buy({ request_id: "r1", new: true }));
  assert.notEqual(a.event_id, b.event_id); assert.equal(lines(t.read("cfo", "budget.md"), "blue cushion").length, 2);
});
// 3. repeat rule uses message IDs first
test("3 two host messages of equal price through two agents are two purchases", async () => {
  const t = setup(); t.store.recordInbound(K("coo").sessionKey, "m1"); t.store.recordInbound(K("clo").sessionKey, "m2");
  await t.bus.publish("coo", buy(), K("coo")); const b = await t.bus.publish("clo", buy(), K("clo"));
  assert.equal(b.duplicate, undefined); assert.equal(lines(t.read("cfo", "budget.md"), "blue cushion").length, 2);
});
test("3 a repeat that code still detects tells the agent to say so", async () => {
  const t = setup();
  await t.bus.publish("coo", buy({ request_id: "a1" })); const b = await t.bus.publish("clo", buy({ request_id: "b1" }));
  assert.equal(b.duplicate, true); assert.match(b.tell_ceo, /already recorded/);
});
// 4. ordinary names
test("4 item search ignores case and extra spaces; unknown names return the closest", async () => {
  const t = setup();
  await t.bus.publish("clo", buy({ item: "Blue  Cushion", request_id: "r1" }));
  assert.equal(t.bus.read("coo", { view: "spent", item: "blue cushion" }).spent, 470);
  assert.equal(t.bus.read("coo", { item: " BLUE cushion " }).count, 1);
  const r = t.bus.read("coo", { view: "spent", item: "blue cushon" });
  assert.equal(r.found, false); assert.deepEqual(r.closest, ["Blue Cushion"]); assert.equal(r.spent, undefined);
});
test("4 different items are never added together silently", async () => {
  const t = setup();
  await t.bus.publish("clo", buy({ item: "blue cushion", request_id: "r1" })); await t.bus.publish("clo", buy({ item: "blue cushions big", request_id: "r2", amount: 900 }));
  assert.equal(t.bus.read("coo", { view: "spent", item: "blue cushion" }).spent, 470);
});
test("4 the same item with different capitals is one item for a repeat", async () => {
  const t = setup(); const a = await t.bus.publish("clo", buy({ request_id: "r1" })); const b = await t.bus.publish("clo", buy({ item: "BLUE CUSHION", request_id: "r1" }));
  assert.equal(b.duplicate, true);
});
// 5. calendar ranges
test("5 an event inside a busy multi-day trip is a conflict", async () => {
  const t = setup({ wake: async () => ({ ok: true, text: "later" }) });
  await t.bus.publish("coo", cal({ title: "trip", start: "2027-01-20 00:00", end: "2027-01-23 00:00", block: "busy", ceo_words: "block it", request_id: "t1" }));
  const r = await t.bus.publish("coo", cal({ title: "lunch", start: "2027-01-21 12:00", end: "2027-01-21 13:00", request_id: "t2" }));
  assert.equal(r.conflict, "trip");
});
test("5 the calendar view lists a trip when asked about its second day", async () => {
  const t = setup();
  await t.bus.publish("coo", cal({ title: "trip", start: "2027-01-20 00:00", end: "2027-01-23 00:00", request_id: "t1" }));
  assert.equal(t.bus.read("coo", { view: "calendar", from: "2027-01-21", to: "2027-01-21" }).entries.length, 1);
  assert.equal(t.bus.read("coo", { view: "calendar", from: "2027-01-23", to: "2027-01-23" }).entries.length, 0);
});
test("5 an all-day entry ends at 00:00 of the day after", async () => {
  const t = setup(); const r = await t.bus.publish("coo", cal({ title: "trip", start: "2027-01-20", end: "2027-01-22", all_day: true, request_id: "t1" }));
  assert.match(lines(t.read("cos", "calendar-journal.md"), "trip")[0], /2027-01-20 00:00 \| 2027-01-23 00:00/);
});
// 6. default hour
test("6 an appointment with a start and no end gets one hour and says so", async () => {
  const t = setup(); const r = await t.bus.publish("coo", { type: "calendar.requested", title: "dentist", start: "2027-01-12 10:00", request_id: "d1" });
  assert.equal(r.ok, true); assert.match(r.note, /one hour/); assert.match(lines(t.read("cos", "calendar-journal.md"), "dentist")[0], /2027-01-12 11:00/);
});
test("6 a date with no time and no end is refused", async () => {
  const t = setup(); const r = await t.bus.publish("coo", { type: "calendar.requested", title: "x", start: "2027-01-12", request_id: "d1" });
  assert.equal(r.ok, false);
});
// 7. old records
test("7 bus_read searches old state lines and marks them before the bus", async () => {
  const t = setup(); t.bus.writers.appendRaw("clo", "lifestyle.md", "2026-10-01 | Garden Hose | paid purchase | 300 DOP | run: old | event: old-01");
  const r = t.bus.read("coo", { view: "search", q: "garden hose" });
  assert.equal(r.matches.length, 1); assert.equal(r.matches[0].source, "before the bus"); assert.match(r.matches[0].line, /300/);
});
test("7 old moved entries without a moves mark list only the new time", async () => {
  const t = setup();
  const j = "cos/state/calendar-journal.md".split("/");
  t.bus.writers.appendRaw("cos", "calendar-journal.md", "COS - Meeting - 01182027-0001 | 2027-01-18 14:00 | 2027-01-18 15:00 | written | r1 | e1 | CEO");
  t.bus.writers.appendRaw("cos", "calendar-journal.md", "COS - Meeting - 01182027-0001 | 2027-01-18 14:00 | 2027-01-18 15:00 | moved | r2 | e2 | CEO");
  t.bus.writers.appendRaw("cos", "calendar-journal.md", "COS - Meeting - 01182027-0001 | 2027-01-19 14:00 | 2027-01-19 15:00 | written | r2 | e3 | CEO");
  const r = t.bus.read("coo", { view: "calendar", from: "2027-01-18", to: "2027-01-22" });
  assert.deepEqual(r.entries.map((e) => e.start), ["2027-01-19 14:00"]);
});
// 8. topics
test("8 record.logged with a topic goes to the file the owner's index names", async () => {
  const t = setup();
  const r = await t.bus.publish("cho", { type: "record.logged", owner: "cho", item: "yoga", note: "45 min", topic: "Workouts", request_id: "w1" });
  assert.equal(r.state, "done"); assert.equal(lines(t.read("cho", "workout-tracker.md"), "yoga").length, 1); assert.equal(fs.existsSync(path.join(t.root, "cho", "state", "health-plan.md")), false);
});
test("8 an unknown topic returns the list of topics and writes nothing", async () => {
  const t = setup(); const r = await t.bus.publish("cho", { type: "record.logged", owner: "cho", item: "yoga", note: "x", topic: "../../etc/passwd", request_id: "w1" });
  assert.equal(r.ok, false); assert.deepEqual(r.topics, ["workouts", "sleep"]); assert.equal(t.store.counts().events, 0);
});
test("8 a topic whose index file name is not a plain file name is refused", async () => {
  const t = setup(); fs.appendFileSync(path.join(t.root, "cho", "state", "topics.md"), "bad | ../../x.md | cols | 2026\n");
  const r = await t.bus.publish("cho", { type: "record.logged", owner: "cho", item: "y", note: "x", topic: "bad", request_id: "w2" });
  assert.equal(r.ok, false);
});
// 9. crash after the calendar line
test("9 a calendar event cut by a crash after its line was written is closed at start without waking the CoS", async () => {
  const t = setup(); const v = validatePublish("coo", cal({ request_id: "c1" })).ev;
  const { event } = t.store.publish(v, { deadlineMs: -1000 });
  const { planCalendar } = await import("../src/calendar.js"); const plan = planCalendar(event, t.root);
  t.store.tx(() => { for (const l of plan.lines) t.store.addWrite(event.id, l.tag, l.agent, l.file, l.line); });
  t.bus.writers.run(event);
  const bus2 = t.reopen(); await bus2.recover();
  assert.equal(bus2.store.get(event.id).state, "done"); assert.equal(t.calls.length, 0);
  assert.equal(lines(t.read("cos", "calendar-journal.md"), "dentist").length, 1);
});
// 10. no direct writes
test("10 the bus arm policy denies every tool that can write a bus-owned file", () => {
  const p = toolPolicy();
  for (const x of ["write", "edit", "apply_patch", "exec", "process"]) assert.ok(p.deny.includes(x), x);
  assert.ok(p.alsoAllow.includes("bus_publish") && p.alsoAllow.includes("read"));
  assert.deepEqual(p.agentToAgent, { send: [] });
});
// 11. notices
test("11 one notice per failed event goes through the send function, never twice", async () => {
  const t = setup({ wake: async () => ({ ok: false, error: "gone" }) });
  await t.bus.publish("coo", { type: "question.asked", to: "cfo", question: "q?", request_id: "q1" });
  await t.bus.dispatcher.sweep(); await t.bus.dispatcher.sweep();
  assert.equal(t.sent.length, 1); assert.match(t.sent[0].text, /not delivered|could not deliver/);
  assert.equal(t.store.notices().length, 1);
});
import { createInboundHandler } from "../src/inbound.js";
test("1 the message_received hook stores the host message ID by session, and ignores events without one", () => {
  const t = setup(); const h = createInboundHandler(t.store);
  h({ messageId: "1760000000.000100", content: "hi" }, { sessionKey: "agent:clo:slack:channel:c1" });
  assert.equal(t.store.latestInbound("agent:clo:slack:channel:c1"), "1760000000.000100");
  h({ content: "no id" }, { sessionKey: "agent:clo:slack:channel:c1" }); h(null, null);
  assert.equal(t.store.latestInbound("agent:clo:slack:channel:c1"), "1760000000.000100");
  h({ messageId: "1760000009.000200", sessionKey: "agent:clo:slack:channel:c1" }, {});
  assert.equal(t.store.latestInbound("agent:clo:slack:channel:c1"), "1760000009.000200");
});
test("12 a correction replaces the paid amount and a refund takes it off; planned is never spent", async () => {
  const t = setup();
  await t.bus.publish("clo", buy({ status: "planned", amount: 450, request_id: "p1" })); await t.bus.publish("clo", buy({ amount: 470, request_id: "p2" }));
  assert.equal(t.bus.read("coo", { view: "spent", item: "blue cushion" }).spent, 470);
  const c = await t.bus.publish("clo", buy({ status: "corrected", amount: 480, request_id: "p3" })); assert.equal(c.ok, true);
  assert.equal(t.bus.read("coo", { view: "spent", item: "blue cushion" }).spent, 480);
  assert.equal(lines(t.read("cfo", "budget.md"), "blue cushion").length, 3);
  await t.bus.publish("clo", buy({ status: "refunded", amount: 480, request_id: "p4" }));
  assert.equal(t.bus.read("coo", { view: "spent", item: "blue cushion" }).spent, 0);
  const none = await t.bus.publish("clo", buy({ item: "red kettle", status: "refunded", request_id: "p5" })); assert.equal(none.ok, false); assert.match(none.error, /no paid purchase/);
});
import { createBus } from "../src/bus.js";
test("13 a step-limited bus refuses event types that are not on it yet", async () => {
  const t = setup(); const bus = createBus({ store: t.store, root: t.root, wake: async () => ({ ok: true, text: "x" }), allowedTypes: ["purchase.recorded"] });
  const ok = await bus.publish("clo", buy({ request_id: "a" })); assert.equal(ok.ok, true);
  const no = await bus.publish("coo", cal({ request_id: "b" })); assert.equal(no.ok, false); assert.match(no.error, /not on the bus yet/);
});
test("14 view told: what the CEO last told an agent, not what the agent sent on", async () => {
  const t = setup();
  await t.bus.publish("cfo", { type: "record.logged", owner: "cfo", item: "index fund", note: "300", amount: 300, request_id: "a" });
  await t.bus.publish("cho", buy({ item: "pilates class", owner: "cho", amount: 250, request_id: "b" }));
  const cfo = t.bus.read("coo", { view: "told", agent: "cfo" }); assert.equal(cfo.told[0].item, "index fund");
  const cho = t.bus.read("coo", { view: "told", agent: "cho" }); assert.equal(cho.told[0].item, "pilates class");
  const named = t.bus.read("coo", { view: "told", agent: "cfo", item: "pilates class" }); assert.equal(named.count, 0);
});
test("14 a woken agent's event is not something the CEO told it", async () => {
  const t = setup(); t.store.recordInbound(K("coo").sessionKey, "m1");
  const q = await t.bus.publish("coo", { type: "question.asked", to: "cho", question: "plan?" }, K("coo"));
  await t.bus.publish("cho", { type: "record.logged", owner: "cho", item: "meal plan", note: "x" }, { sessionKey: `agent:cho:bus:${q.event_id}:1` });
  assert.equal(t.bus.read("coo", { view: "told", agent: "cho" }).count, 0);
});
test("15 a chief told directly about a purchase is its owner when it names none; the COO and the CFO must name one", async () => {
  const t = setup();
  const a = await t.bus.publish("clo", { type: "purchase.recorded", item: "blue jar", status: "paid", amount: 470, request_id: "o1" }); assert.equal(a.ok, true);
  assert.equal(lines(t.read("clo", "lifestyle.md"), "blue jar").length, 1);
  const b = await t.bus.publish("coo", { type: "purchase.recorded", item: "red jar", status: "paid", amount: 470, request_id: "o2" }); assert.equal(b.ok, false); assert.match(b.error, /missing owner/);
});
