// stage56.mjs <scratch home loop1 folder> crash|planned <item> <owner> <amount> : stages a purchase event the way a crash leaves it (handover 56 hard cases).
// Uses the plugin code that is INSTALLED in the scratch state folder. crash = both lines planned, only the first written, the event unfinished. planned = lines planned, none written.
import path from "node:path";
const [L, mode, item, owner, amount] = process.argv.slice(2);
const src = path.join(L, "state", "extensions", "event-bus", "src") + "/";
const { openStore } = await import(src + "store.js"); const { createWriters } = await import(src + "writers.js"); const { validatePublish } = await import(src + "validate.js");
const store = openStore(path.join(L, "bus", "bus.sqlite")); const writers = createWriters({ store, root: path.join(L, "workspaces") });
const v = validatePublish(owner, { type: "purchase.recorded", item, status: "paid", amount: Number(amount), currency: "DOP", owner, request_id: "stage-" + item }); if (!v.ok) { console.log("invalid", v.error); process.exit(1); }
const ev = v.ev; ev.host_msg = true; ev.woken = false;
const { event } = store.publish(ev, { deadlineMs: 1000 });
writers.plan(event);
if (mode === "crash") { try { writers.run(event, { crashAfter: 1 }); } catch { /* the simulated crash */ } }
console.log(event.id); store.close();
