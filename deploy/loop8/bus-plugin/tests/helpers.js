import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { openStore } from "../src/store.js";
import { createBus } from "../src/bus.js";
export function setup({ wake, limits, now, topics = true } = {}) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "bus-test-"));
  const root = path.join(dir, "ws");
  for (const a of ["coo", "cos", "cho", "cfo", "clo"]) fs.mkdirSync(path.join(root, a, "state"), { recursive: true });
  fs.writeFileSync(path.join(root, "cfo", "state", "budget.md"), "# budget\n2026-10-22 | weekly grocery budget | standing | 150 USD | synthetic seed\n");
  fs.writeFileSync(path.join(root, "cos", "state", "calendar-journal.md"), "name | start | end | status | run ID | event ID | requested by\n");
  if (topics) { fs.writeFileSync(path.join(root, "cho", "state", "topics.md"), "# topics\nworkouts | workout-tracker.md | date, what, minutes | 2026-11-02\nsleep | self-care-tracker.md | date, hours | 2026-11-03\n"); fs.writeFileSync(path.join(root, "cho", "state", "workout-tracker.md"), "# workouts\n"); fs.writeFileSync(path.join(root, "cho", "state", "self-care-tracker.md"), "# sleep\n"); }
  const calls = [];
  const sent = [];
  const w = wake ?? (async (x) => { calls.push(x); return { ok: true, text: "done in test" }; });
  const store = openStore(path.join(dir, "bus.sqlite"), now ? { now } : {});
  const notify = async (n) => { sent.push(n); return { ok: true }; };
  const bus = createBus({ store, root, wake: async (x) => { calls.push(x); return w(x); }, limits: limits ?? { retries: 2, wakeMs: 500 }, notify });
  const read = (a, f) => fs.readFileSync(path.join(root, a, "state", f), "utf8");
  return { dir, root, store, bus, calls, sent, read, reopen: () => { store.close(); const s2 = openStore(path.join(dir, "bus.sqlite")); return createBus({ store: s2, root, wake: w, limits: { retries: 2, wakeMs: 500 }, notify }); } };
}
export const lines = (t, needle) => t.split("\n").filter((l) => l.includes(needle));
