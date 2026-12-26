// Handover 56, Part 1: the mix the install script makes (purchases on the bus, the rest the old way). Each test failed on the handover-55 code first.
import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { spawn } from "node:child_process";
import { setup, lines } from "./helpers.js";
import { openStore } from "../src/store.js";
import { createBus } from "../src/bus.js";

const buy = (o = {}) => ({ type: "purchase.recorded", item: "camera strap", status: "paid", amount: 480, currency: "DOP", owner: "clo", ...o });
const ECOM = "date, site, item, amount, order no, status, courier, shipper, tracking, pounds, import cost DOP, price/pound DOP, total cost DOP, note, run ID, event ID";
function liveLayout(t) {   // the shape of the live topic index: the file column starts with state/, one csv file, one file whose columns do not fit a purchase
  const w = (a, f, x) => fs.writeFileSync(path.join(t.root, a, "state", f), x);
  w("clo", "topics.md", `# topics\nlifestyle | state/lifestyle.md | columns not read | 2026-11-01\nonline purchases | state/ecommerce-purchases.md | ${ECOM} | 2026-11-02\npet care | state/pet-care.md | date, what, dog, details, run ID, event ID | 2026-11-03\nvehicle parts | state/vehicle-parts.csv | columns not read | 2026-11-04\nreading | state/reading-list.md | date, what, title, author, run ID, event ID | 2026-11-05\n`);
  w("clo", "ecommerce-purchases.md", `# Ecommerce purchases\nColumns: ${ECOM.replace(/, /g, " | ")}\n`);
  w("clo", "lifestyle.md", "# lifestyle\n"); w("clo", "pet-care.md", "# pets\n"); w("clo", "vehicle-parts.csv", "part,date\n"); w("clo", "reading-list.md", "# reading\n");
}

// 2. purchases go to the owner's topic file
test("2 a purchase with a topic goes to the owner's topic file in the layout of its columns; the CFO line stays in the budget", async () => {
  const t = setup(); liveLayout(t);
  const r = await t.bus.publish("clo", buy({ topic: "online purchases", request_id: "r1" }));
  assert.equal(r.ok, true, JSON.stringify(r)); assert.equal(r.state, "done");
  const l = lines(t.read("clo", "ecommerce-purchases.md"), "camera strap"); assert.equal(l.length, 1);
  const cols = l[0].split("|").map((x) => x.trim()); assert.equal(cols.length, 16);
  assert.equal(cols[2], "camera strap"); assert.equal(cols[3], "480"); assert.equal(cols[5], "paid"); assert.equal(cols[15], r.event_id);
  assert.equal(lines(t.read("clo", "lifestyle.md"), "camera strap").length, 0);
  assert.equal(lines(t.read("cfo", "budget.md"), "camera strap").length, 1);
  const s = t.bus.read("coo", { view: "spent", item: "camera strap" }); assert.equal(s.found, true); assert.equal(s.totals.DOP, 480);
});
test("2 without a topic the purchase goes to the default owner file", async () => {
  const t = setup(); liveLayout(t);
  await t.bus.publish("clo", buy({ item: "garden gloves", request_id: "r2" }));
  assert.equal(lines(t.read("clo", "lifestyle.md"), "garden gloves").length, 1);
});
test("2 an unknown topic returns the topic list and writes nothing; a topic whose columns do not fit a purchase, or a csv file, is refused", async () => {
  const t = setup(); liveLayout(t);
  const u = await t.bus.publish("clo", buy({ topic: "sailing", request_id: "r3" })); assert.equal(u.ok, false); assert.ok(u.topics.includes("online purchases"));
  const p = await t.bus.publish("clo", buy({ topic: "pet care", request_id: "r4" })); assert.equal(p.ok, false); assert.match(p.error, /columns/);
  const c = await t.bus.publish("clo", buy({ topic: "vehicle parts", request_id: "r5" })); assert.equal(c.ok, false);
  assert.equal(t.read("cfo", "budget.md").includes("camera strap"), false); assert.equal(t.store.counts().events, 0);
});
test("2 the topic index of the live layout (file column starts with state/) works for record.logged too", async () => {
  const t = setup(); liveLayout(t);
  const r = await t.bus.publish("clo", { type: "record.logged", owner: "clo", item: "Quiet Rivers", note: "to read", topic: "reading", request_id: "r6" });
  assert.equal(r.ok, true, JSON.stringify(r)); assert.equal(lines(t.read("clo", "reading-list.md"), "Quiet Rivers").length, 1);
});

// 3. spent: one total per currency
test("3 spent gives one total per currency and never adds DOP to USD", async () => {
  const t = setup();
  await t.bus.publish("cho", buy({ item: "foam roller", amount: 100, owner: "cho", request_id: "a" }));
  await t.bus.publish("cho", buy({ item: "foam roller", amount: 35, currency: "USD", owner: "cho", request_id: "b" }));
  const s = t.bus.read("coo", { view: "spent", item: "foam roller" });
  assert.deepEqual(s.totals, { DOP: 100, USD: 35 }); assert.notEqual(s.spent, 135);
});

// 4. a missing bus line is found and reported, never put back silently
test("4 a bus line lost by a rewrite from an older copy is reported (event, no content) and not put back", async () => {
  const t = setup(); const alerts = []; t.bus.setAlert?.(() => alerts.push(1));
  const a = await t.bus.publish("clo", buy({ item: "tea set", request_id: "a" })); await t.bus.publish("clo", buy({ item: "desk fan", request_id: "b" }));
  const f = path.join(t.root, "clo", "state", "lifestyle.md");
  fs.writeFileSync(f, fs.readFileSync(f, "utf8").split("\n").filter((l) => !l.includes("tea set")).join("\n"));   // the agent rewrote its file from an older copy
  const v = await t.bus.verify();
  assert.equal(v.missing.length, 1); assert.equal(v.missing[0].event_id, a.event_id); assert.equal(JSON.stringify(v).includes("tea set"), false);
  assert.equal(lines(fs.readFileSync(f, "utf8"), "tea set").length, 0);   // not put back
  const v2 = await t.bus.verify(); assert.equal(v2.missing.length, 1); assert.equal(t.sent.filter((n) => /missing/.test(n.text)).length, 1);   // reported once
  assert.equal((await t.bus.verify()).missing.length, 1);
  assert.equal(t.store.get(a.event_id).state, "done");
});
test("4 a line that is there twice is reported as doubled; a line put back by hand is no longer missing", async () => {
  const t = setup(); const a = await t.bus.publish("clo", buy({ item: "tea set", request_id: "a" }));
  const f = path.join(t.root, "clo", "state", "lifestyle.md"); const body = fs.readFileSync(f, "utf8");
  fs.appendFileSync(f, body.split("\n").filter((l) => l.includes("tea set")).join("\n") + "\n");
  assert.equal((await t.bus.verify()).doubled.length, 1);
  fs.writeFileSync(f, "# lifestyle\n"); assert.equal((await t.bus.verify()).missing.length, 1);
  fs.writeFileSync(f, body); const ok = await t.bus.verify(); assert.equal(ok.missing.length, 0); assert.equal(ok.doubled.length, 0);
  assert.ok(a.event_id);
});

// 5. check and append are one locked step across processes
test("5 two real processes appending the same line write it once", async () => {
  const t = setup(); const a = await t.bus.publish("clo", buy({ item: "tea set", request_id: "a" }));
  // a fresh event whose lines are planned but not written, then two processes run it at the same moment
  const ev = (await t.bus.publish("clo", buy({ item: "desk fan", request_id: "b" }))).event_id;
  const f = path.join(t.root, "clo", "state", "lifestyle.md");
  fs.writeFileSync(f, fs.readFileSync(f, "utf8").split("\n").filter((l) => !l.includes("desk fan")).join("\n"));
  t.store.db.prepare("update writes set done = 0 where event_id = ?").run(ev);
  const src = new URL("../src/", import.meta.url).href;
  const child = `import fs from "node:fs"; import { openStore } from "${src}store.js"; import { createWriters } from "${src}writers.js";
    const o = fs.appendFileSync; fs.appendFileSync = (...x) => { Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 400); return o(...x); };
    const store = openStore(process.argv[1]); const w = createWriters({ store, root: process.argv[2] }); w.recover(); store.close();`;
  const run = () => new Promise((res) => { const p = spawn(process.execPath, ["--input-type=module", "-e", child, path.join(t.dir, "bus.sqlite"), t.root], { stdio: "inherit" }); p.on("exit", res); });
  await Promise.all([run(), run()]);
  assert.equal(lines(fs.readFileSync(f, "utf8"), "desk fan").length, 1);
  assert.equal(lines(fs.readFileSync(path.join(t.root, "cfo", "state", "budget.md"), "utf8"), "desk fan").length, 1);
});

// 6. one generic phone alert per failed event or missing line; a failed alert never blocks
test("6 one generic alert per failed event, none for a good event, and a failing alert blocks nothing", async () => {
  const alerts = []; const t = setup({ wake: async () => ({ ok: false, error: "no answer" }), limits: { retries: 0, wakeMs: 50 } });
  t.bus.setAlert((x) => { alerts.push(x); throw new Error("phone down"); });
  const q = await t.bus.publish("coo", { type: "question.asked", to: "cho", question: "plan?", request_id: "q1" });
  assert.equal(q.ok, false); assert.equal(alerts.length, 1); assert.equal(alerts[0], "LifeOS: a record needs checking");
  const p = await t.bus.publish("clo", buy({ item: "tea set", request_id: "a" })); assert.equal(p.ok, true); assert.equal(alerts.length, 1);
  const f = path.join(t.root, "clo", "state", "lifestyle.md"); fs.writeFileSync(f, "# lifestyle\n");
  await t.bus.verify(); await t.bus.verify(); assert.equal(alerts.length, 2);
});
test("2 view topics lists the owner's topics a purchase can go to", async () => {
  const t = setup(); liveLayout(t);
  const r = t.bus.read("coo", { view: "topics", agent: "clo" });
  assert.deepEqual(r.purchase_topics, ["online purchases"]); assert.ok(r.other_topics.includes("pet care")); assert.ok(r.other_topics.includes("vehicle parts"));
});
test("3 an item name with a remark in brackets is the same item: both purchases are added in spent", async () => {
  const t = setup();
  await t.bus.publish("clo", buy({ item: "tea set", amount: 320, request_id: "a" })); await t.bus.publish("clo", buy({ item: "tea set (second one)", amount: 320, request_id: "b" }));
  assert.equal(t.bus.read("coo", { view: "spent", item: "Tea set" }).totals.DOP, 640);
});
