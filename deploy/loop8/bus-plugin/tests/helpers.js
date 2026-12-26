import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { openStore } from "../src/store.js";
import { createBus } from "../src/bus.js";
export function setup({ wake, limits, now } = {}) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "bus-test-"));
  const root = path.join(dir, "ws");
  for (const a of ["coo", "cos", "cho", "cfo", "clo"]) fs.mkdirSync(path.join(root, a, "state"), { recursive: true });
  fs.writeFileSync(path.join(root, "cfo", "state", "budget.md"), "# budget\n2026-10-22 | weekly grocery budget | standing | 150 USD | synthetic seed\n");
  fs.writeFileSync(path.join(root, "cos", "state", "calendar-journal.md"), "name | start | end | status | run ID | event ID | requested by\n");
  const calls = [];
  const w = wake ?? (async (x) => { calls.push(x); return { ok: true, text: "done in test" }; });
  const store = openStore(path.join(dir, "bus.sqlite"), now ? { now } : {});
  const bus = createBus({ store, root, wake: async (x) => { calls.push(x); return w(x); }, limits: limits ?? { retries: 2, wakeMs: 500 } });
  const read = (a, f) => fs.readFileSync(path.join(root, a, "state", f), "utf8");
  return { dir, root, store, bus, calls, read, reopen: () => { store.close(); const s2 = openStore(path.join(dir, "bus.sqlite")); return createBus({ store: s2, root, wake: w, limits: { retries: 2, wakeMs: 500 } }); } };
}
export const lines = (t, needle) => t.split("\n").filter((l) => l.includes(needle));
