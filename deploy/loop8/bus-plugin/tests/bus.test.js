import test from "node:test";
import assert from "node:assert/strict";
import { setup, lines } from "./helpers.js";
import { validatePublish, secretLike } from "../src/validate.js";

const buy = (o = {}) => ({ type: "purchase.recorded", request_id: "r1", item: "test-cushion9", status: "planned", amount: 450, currency: "DOP", owner: "clo", ...o });

test("from is set by code: a model cannot pose as another agent", async () => {
  const t = setup();
  const r = await t.bus.publish("clo", { ...buy(), from: "coo" });
  assert.equal(r.ok, true);
  assert.equal(t.store.get(r.event_id).from_agent, "clo");
});
test("a purchase lands in the owner file and the CFO file, once each, and is read back", async () => {
  const t = setup();
  const r = await t.bus.publish("clo", buy());
  assert.equal(r.state, "done");
  assert.equal(lines(t.read("clo", "lifestyle.md"), "test-cushion9").length, 1);
  assert.equal(lines(t.read("cfo", "budget.md"), "test-cushion9").length, 1);
});
test("the same event twice is stored once and returns the first result", async () => {
  const t = setup();
  const a = await t.bus.publish("coo", buy()), b = await t.bus.publish("coo", buy());
  assert.equal(b.duplicate, true); assert.equal(b.event_id, a.event_id);
  assert.equal(lines(t.read("cfo", "budget.md"), "test-cushion9").length, 1);
});
test("two real purchases of the same item in two requests are two events", async () => {
  const t = setup();
  await t.bus.publish("coo", buy({ status: "paid", request_id: "r1" }));
  const b = await t.bus.publish("coo", buy({ status: "paid", request_id: "r2" }));
  assert.equal(b.duplicate, undefined);
  assert.equal(lines(t.read("cfo", "budget.md"), "test-cushion9").length, 2);
});
test("a chief repeating a purchase the COO already published adds no second CFO line", async () => {
  const t = setup();
  await t.bus.publish("coo", buy({ status: "paid", request_id: "r1" }));
  const b = await t.bus.publish("clo", buy({ status: "paid", request_id: "chief-own" }));
  assert.equal(b.duplicate, true);
  assert.equal(lines(t.read("cfo", "budget.md"), "test-cushion9").length, 1);
});
test("a payment is linked to its plan by code", async () => {
  const t = setup();
  const p = await t.bus.publish("clo", buy({ request_id: "r1" }));
  const d = await t.bus.publish("clo", buy({ status: "paid", amount: 470, request_id: "r2" }));
  assert.equal(d.follows, p.event_id);
  assert.match(lines(t.read("cfo", "budget.md"), "paid")[0], new RegExp(p.event_id));
});
test("a crash between the two lines is completed at the next start without a duplicate", async () => {
  const t = setup();
  const v = validatePublish("clo", buy()).ev;
  const { event } = t.store.publish(v);
  t.bus.writers.plan(event);
  assert.throws(() => t.bus.writers.run(event, { crashAfter: 1 }));
  assert.equal(lines(t.read("clo", "lifestyle.md"), "test-cushion9").length, 1);
  assert.equal(lines(t.read("cfo", "budget.md"), "test-cushion9").length, 0);
  const bus2 = t.reopen(); const r = await bus2.recover();
  assert.equal(r.writes_completed, 1);
  await bus2.recover();
  assert.equal(lines(t.read("clo", "lifestyle.md"), "test-cushion9").length, 1);
  assert.equal(lines(t.read("cfo", "budget.md"), "test-cushion9").length, 1);
  assert.equal(bus2.store.get(event.id).state, "done");
});
test("a crash after the event is stored but before its lines are planned is completed at start", async () => {
  const t = setup();
  const { event } = t.store.publish(validatePublish("clo", buy()).ev, { deadlineMs: -1000 });
  const bus2 = t.reopen(); await bus2.recover();
  assert.equal(lines(t.read("cfo", "budget.md"), "test-cushion9").length, 1);
});
test("budget.set appends a new line and never edits the old one", async () => {
  const t = setup();
  const before = t.read("cfo", "budget.md");
  const r = await t.bus.publish("coo", { type: "budget.set", request_id: "r5", item: "weekly grocery budget", amount: 130, currency: "DOP", reason: "meal plan" });
  assert.equal(r.state, "done");
  const after = t.read("cfo", "budget.md");
  assert.ok(after.startsWith(before)); assert.equal(after.split("\n").length, before.split("\n").length + 1);
});
test("refused: card-like and token-like values, unknown agent, unknown type, a write the sender may not request", async () => {
  const t = setup();
  assert.equal((await t.bus.publish("clo", buy({ note: "card 4111 1111 1111 1111" }))).ok, false);
  assert.equal((await t.bus.publish("clo", buy({ note: "xoxb-1234567890-abcdef" }))).ok, false);
  assert.equal((await t.bus.publish("clo", { type: "question.asked", to: "nobody", question: "hi" })).ok, false);
  assert.equal((await t.bus.publish("clo", { type: "made.up" })).ok, false);
  const r = await t.bus.publish("clo", { type: "budget.set", item: "x", amount: 5 }); assert.equal(r.ok, false);
  const r2 = await t.bus.publish("clo", { type: "record.logged", owner: "cho", item: "test-yoga", note: "45 min" }); assert.equal(r2.ok, false);
  assert.match(r2.error, /only cho/);
  assert.equal(secretLike("paid 470 for a cushion"), false);
});
test("a malformed event gets a short error that says what to correct", async () => {
  const t = setup();
  const r = await t.bus.publish("clo", { type: "purchase.recorded", item: "test-x" });
  assert.equal(r.ok, false); assert.match(r.error, /missing/);
  assert.ok(r.error.length < 200);
  assert.equal(t.store.counts().events, 0);
});
test("deletes are refused", async () => {
  const t = setup();
  const r = await t.bus.publish("coo", { type: "calendar.requested", title: "x", start: "2027-01-01 10:00", end: "2027-01-01 11:00", delete: true });
  assert.equal(r.ok, false); assert.match(r.error, /approval/);
});
test("bus_read hides test items unless the caller names one or asks for them; spent counts paid only", async () => {
  const t = setup();
  await t.bus.publish("clo", buy({ request_id: "r1" }));
  await t.bus.publish("clo", buy({ status: "paid", amount: 470, request_id: "r2" }));
  await t.bus.publish("coo", { type: "record.logged", owner: "clo", item: "real-thing", note: "x", request_id: "r3" });
  assert.equal(t.bus.read("coo", {}).count, 1);
  assert.equal(t.bus.read("coo", { include_tests: true }).count, 3);
  assert.equal(t.bus.read("coo", { item: "test-cushion9" }).count, 2);
  const s = t.bus.read("coo", { view: "spent", item: "test-cushion9" });
  assert.equal(s.spent, 470); assert.deepEqual(s.planned_not_counted, [450]);
});
test("bus_finish: only the agent the event is for can close it", async () => {
  const t = setup({ wake: async () => ({ ok: false, error: "no" }), limits: { retries: 0, wakeMs: 100 } });
  const { event } = t.store.publish(validatePublish("coo", { type: "question.asked", to: "cfo", question: "can we?", request_id: "q" }).ev);
  assert.equal(t.bus.finish("clo", { event_id: event.id, result: "x" }).ok, false);
  assert.equal(t.bus.finish("cfo", { event_id: event.id, result: "yes" }).state, "done");
});
test("the store keeps every state change in the history and only the state changes", async () => {
  const t = setup();
  const r = await t.bus.publish("clo", buy());
  const h = t.store.history(r.event_id).map((x) => x.state);
  assert.deepEqual(h, ["accepted", "done"]);
});
test("event IDs and times are not mistaken for card numbers; a real card number is refused", async () => {
  const t = setup();
  assert.equal((await t.bus.publish("coo", { type: "calendar.requested", request_id: "r-20261225-2233", title: "test-a", start: "2027-01-19 14:00", end: "2027-01-19 15:00", moves: "bus-20261225223311-0001" })).error?.includes("card"), false);
  assert.equal(secretLike("my card 4539 1488 0343 6467"), true);
  assert.equal(secretLike("event bus-20261225223311-0001 on 2027-01-19 14:00"), false);
});
test("every publish call is logged with its outcome (ok, duplicate, refused)", async () => {
  const t = setup();
  await t.bus.publish("clo", buy()); await t.bus.publish("clo", buy()); await t.bus.publish("clo", { type: "nope" });
  const o = t.store.db.prepare("select outcome from calls order by cid").all().map((x) => x.outcome);
  assert.deepEqual(o, ["ok", "duplicate", "refused"]);
});
