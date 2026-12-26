import test from "node:test";
import assert from "node:assert/strict";
import { setup } from "./helpers.js";

const q = { type: "question.asked", to: "cfo", question: "can we afford this?", request_id: "q1" };
test("a question wakes the agent in its own session and returns the answer", async () => {
  const t = setup({ wake: async () => ({ ok: true, text: "yes, 300 left" }) });
  const r = await t.bus.publish("coo", q);
  assert.equal(r.state, "done"); assert.equal(r.answer, "yes, 300 left");
  assert.match(t.calls[0].sessionKey, /^agent:cfo:bus:bus-/);
});
test("retries at most twice, then failed with one notice", async () => {
  const t = setup({ wake: async () => ({ ok: false, error: "gone" }) });
  const r = await t.bus.publish("coo", q);
  assert.equal(r.ok, false); assert.equal(t.calls.length, 3);
  assert.equal(t.store.get(r.event_id).state, "failed");
  assert.equal(t.store.notices().length, 1);
});
test("a time limit per event, then failed with a notice", async () => {
  const t = setup({ wake: () => new Promise(() => {}), limits: { retries: 1, wakeMs: 60 } });
  const r = await t.bus.publish("coo", q);
  assert.equal(r.state, "failed"); assert.equal(t.calls.length, 2); assert.equal(t.store.notices().length, 1);
});
test("one failed try then success is done", async () => {
  let n = 0; const t = setup({ wake: async () => (++n === 1 ? { ok: false, error: "busy" } : { ok: true, text: "ok" }) });
  const r = await t.bus.publish("coo", q);
  assert.equal(r.state, "done"); assert.equal(t.calls.length, 2);
});
test("an event left delivered by a restart is picked up and finished", async () => {
  const t = setup();
  const { event } = t.store.publish({ ...(await import("../src/validate.js")).validatePublish("coo", q).ev });
  t.store.setState(event.id, "delivered", { attempts: 1, deadline: 1 });
  const bus2 = t.reopen(); const r = await bus2.recover();
  assert.equal(r.redelivered, 1); assert.equal(bus2.store.get(event.id).state, "done");
});
test("an event past its limit that cannot be woken fails with a notice", async () => {
  let clock = 1000; const t = setup({ now: () => clock, wake: async () => ({ ok: false, error: "x" }) });
  const { event } = t.store.publish({ ...(await import("../src/validate.js")).validatePublish("coo", { type: "record.logged", owner: "clo", item: "x", note: "n", request_id: "z" }).ev }, { deadlineMs: 10 });
  clock = 99999; const r = await t.bus.dispatcher.sweep();
  assert.equal(r.failed, 1); assert.equal(t.store.get(event.id).state, "failed"); assert.equal(t.store.notices().length, 1);
});
test("an event still inside its limit is left alone by a second process", async () => {
  const t = setup(); const { event } = t.store.publish((await import("../src/validate.js")).validatePublish("coo", q).ev);
  t.store.setState(event.id, "delivered", { attempts: 1, deadline: Date.now() + 60000 });
  const r = await t.reopen().recover(); assert.equal(r.redelivered, 0); assert.equal(t.calls.length, 0);
});
test("two processes cannot both claim one stale event", async () => {
  const t = setup(); const { event } = t.store.publish((await import("../src/validate.js")).validatePublish("coo", q).ev);
  assert.equal(t.store.claim(event.id, event.deadline, 5), true); assert.equal(t.store.claim(event.id, event.deadline, 6), false);
});
