import test from "node:test";
import assert from "node:assert/strict";
import { setup, lines } from "./helpers.js";

const cal = (o = {}) => ({ type: "calendar.requested", request_id: "c1", title: "test-meeting", start: "2027-01-19 14:00", end: "2027-01-19 15:00", ...o });
test("a calendar entry appends the journal line in today's format and never touches the header", async () => {
  const t = setup(); const before = t.read("cos", "calendar-journal.md");
  const r = await t.bus.publish("coo", cal());
  assert.equal(r.state, "done");
  const j = t.read("cos", "calendar-journal.md"); assert.ok(j.startsWith(before));
  const l = lines(j, "test-meeting")[0].split(" | ");
  assert.deepEqual(l.slice(0, 4), ["test-meeting", "2027-01-19 14:00", "2027-01-19 15:00", "written"]); assert.equal(l[6], "CEO");
});
test("non-blocking by default; block=busy only on the CEO's own words", async () => {
  const t = setup();
  await t.bus.publish("coo", cal({ block: "busy" })); // no CEO words: ignored
  assert.doesNotMatch(t.read("cos", "calendar-journal.md"), /block=busy/);
  await t.bus.publish("coo", cal({ title: "test-call", start: "2027-01-20 10:00", end: "2027-01-20 11:00", block: "busy", ceo_words: "block that time", request_id: "c2" }));
  assert.match(t.read("cos", "calendar-journal.md"), /block=busy/);
});
test("code adds the privacy mark for the CHO and CFO and for private entries", async () => {
  const t = setup();
  await t.bus.publish("cho", cal({ title: "test-checkup", request_id: "c3" }));
  assert.match(lines(t.read("cos", "calendar-journal.md"), "test-checkup")[0], /privacy=high/);
  await t.bus.publish("clo", cal({ title: "test-plain", request_id: "c4", start: "2027-01-21 09:00", end: "2027-01-21 10:00" }));
  assert.doesNotMatch(lines(t.read("cos", "calendar-journal.md"), "test-plain")[0], /privacy/);
});
test("a real conflict writes a conflict line and wakes the CoS", async () => {
  const t = setup({ wake: async () => ({ ok: true, text: "try 16:00" }) });
  await t.bus.publish("coo", cal({ title: "test-block", block: "busy", ceo_words: "I am busy then", request_id: "c5" }));
  const r = await t.bus.publish("clo", cal({ title: "test-other", start: "2027-01-19 14:30", end: "2027-01-19 15:30", request_id: "c6" }));
  assert.equal(r.conflict, "test-block"); assert.equal(r.proposal, "try 16:00");
  assert.match(lines(t.read("cos", "calendar-journal.md"), "test-other")[0], /conflict.*reason=overlaps test-block/);
  assert.equal(t.calls[0].sessionKey.startsWith("agent:cos:bus:"), true);
});
test("a moved entry: a calendar read lists only the new time", async () => {
  const t = setup();
  const a = await t.bus.publish("coo", cal({ title: "test-meeting", start: "2027-01-18 14:00", end: "2027-01-18 15:00", request_id: "m1" }));
  await t.bus.publish("coo", cal({ title: "test-meeting", moves: a.event_id, request_id: "m2" }));
  const r = t.bus.read("coo", { view: "calendar", from: "2027-01-18", to: "2027-01-22", include_tests: true });
  assert.deepEqual(r.entries.map((e) => e.start), ["2027-01-19 14:00"]);
  assert.equal(lines(t.read("cos", "calendar-journal.md"), "moved").length, 1);
});
test("moving an entry that does not exist is refused with a short error", async () => {
  const t = setup(); const r = await t.bus.publish("coo", cal({ moves: "bus-nope" }));
  assert.equal(r.ok, false); assert.match(r.error, /no calendar entry/);
});
