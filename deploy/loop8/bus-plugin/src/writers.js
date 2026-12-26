// Writers: code appends the lines. Append only; read back before reporting done; a crash between two lines is completed
// by recover() without a duplicate (each line carries its event ID, and a line is appended only when that marker is absent).
import fs from "node:fs";
import path from "node:path";
import { OWNER_FILE, RECORD_FILE } from "./config.js";

const day = (ts) => new Date(ts - 4 * 3600 * 1000).toISOString().slice(0, 10); // AST, same as the agents' dates
const marker = (id, tag = "") => `event: ${id}${tag}`;

// A topic file has its own columns (the owner's index lists them). The purchase line is built column by column from those names;
// a column the bus knows nothing about holds a dash. Used only when the owner's topic fits (see columnsFit).
const COL = { date: /^date( added)?$/, item: /^(item|what|item name)$/, amount: /^amount$/, status: /^status$/, note: /^(note|notes)$/, run: /^run id$/, event: /^event id$/ };
export const parseColumns = (s) => String(s ?? "").split(",").map((x) => x.trim().toLowerCase()).filter(Boolean);
export const columnsFit = (cols) => cols.some((c) => COL.item.test(c)) && cols.some((c) => COL.amount.test(c)) && cols.some((c) => COL.event.test(c));
export function topicLine(cols, ev, d) {
  const f = ev.fields, amount = `${f.amount}${f.currency && f.currency !== "DOP" ? " " + f.currency : ""}`;
  return cols.map((c) => (COL.date.test(c) ? d : COL.item.test(c) ? ev.item : COL.amount.test(c) ? amount : COL.status.test(c) ? ev.status : COL.note.test(c) ? (ev.follows ? "follows " + ev.follows : "—") : COL.run.test(c) ? ev.request_id : COL.event.test(c) ? ev.id : "—")).join(" | ");
}

export function buildLines(ev, extra = null) {
  if (ev.type === "calendar.requested") return extra ?? [];
  const f = ev.fields, d = day(ev.ts), m = marker(ev.id), run = `run: ${ev.request_id}`;
  if (ev.type === "purchase.recorded") {
    const owner = f.owner;
    const follows = ev.follows ? ` | follows: ${ev.follows}` : "";
    return [
      { tag: "", agent: owner, file: f.file ?? OWNER_FILE[owner], line: f.file && f.columns ? topicLine(parseColumns(f.columns), ev, d) : `${d} | ${ev.item} | ${ev.status} purchase | ${f.amount} ${f.currency}${follows} | ${run} | ${m}` },
      { tag: ".cfo", agent: "cfo", file: OWNER_FILE.cfo, line: `${d} | Purchase: ${ev.item} | ${ev.status} | ${f.currency} ${f.amount} | owner: ${owner.toUpperCase()}${follows ? " | paid update of planned event: " + ev.follows : ""} | ${run} | ${m}` },
    ];
  }
  if (ev.type === "budget.set") return [{ tag: "", agent: "cfo", file: OWNER_FILE.cfo, line: `${d} | ${ev.item} | budget set | ${f.currency} ${f.amount} per week | reason: ${f.reason || "-"} | ${run} | ${m}` }];
  if (ev.type === "record.logged") return [{ tag: "", agent: f.owner, file: f.file ?? RECORD_FILE[f.owner], line: `${d} | ${ev.item} | ${f.note || "logged"}${f.amount ? " | " + f.amount + " " + (f.currency || "DOP") : ""} | ${run} | ${m}` }];
  return [];
}

export function createWriters({ store, root }) {
  const filePath = (agent, file) => path.join(root, agent, "state", file);
  // A line is present when an identical line exists in the file; every line carries its event ID, so this is exact.
  const countOf = (agent, file, line) => {
    const p = filePath(agent, file);
    if (!fs.existsSync(p)) return 0;
    return fs.readFileSync(p, "utf8").split("\n").filter((l) => l === line).length;
  };
  // The check and the append are ONE step under the store's write lock, so the gateway and a CLI run (two processes) cannot both append the same line.
  const applyOne = (w) => store.tx(() => {
    const p = filePath(w.agent, w.file);
    fs.mkdirSync(path.dirname(p), { recursive: true });
    if (countOf(w.agent, w.file, w.line) === 0) {
      const cur = fs.existsSync(p) ? fs.readFileSync(p, "utf8") : "";
      fs.appendFileSync(p, (cur && !cur.endsWith("\n") ? "\n" : "") + w.line + "\n");
    }
    if (countOf(w.agent, w.file, w.line) !== 1) throw new Error(`read-back failed for ${w.agent}/${w.file}`); // never report done on a line that is not there exactly once
    store.markWrite(w.event_id, w.tag);
  });
  return {
    // Register all lines of an event in the store first (one transaction), then write them. Both land or the event stays unfinished.
    plan(ev) { store.tx(() => { for (const l of buildLines(ev)) store.addWrite(ev.id, l.tag, l.agent, l.file, l.line); }); },
    run(ev, { crashAfter = null } = {}) {
      const ws = store.writesOf(ev.id);
      let n = 0;
      for (const w of ws) { if (!w.done) applyOne(w); n += 1; if (crashAfter !== null && n >= crashAfter) throw new Error("simulated crash"); }
      return store.writesOf(ev.id).every((w) => w.done);
    },
    recover() { let fixed = 0; for (const w of store.pendingWrites()) { applyOne(w); fixed += 1; } return fixed; },
    countOf,
    // Compares every line the bus wrote with its file. Returns where a line is missing or doubled (event, agent, file: never the line). Never writes.
    verify() {
      const cache = new Map(), out = { checked: 0, missing: [], doubled: [] };
      for (const w of store.doneWrites()) {
        const key = `${w.agent}/${w.file}`;
        if (!cache.has(key)) { const p = filePath(w.agent, w.file); cache.set(key, fs.existsSync(p) ? fs.readFileSync(p, "utf8").split("\n") : []); }
        const n = cache.get(key).filter((l) => l === w.line).length; out.checked += 1;
        const item = { event_id: w.event_id, tag: w.tag, agent: w.agent, file: w.file };
        if (n === 0) out.missing.push(item); else if (n > 1) out.doubled.push(item);
      }
      return out;
    },
    appendRaw(agent, file, line) { const p = filePath(agent, file); fs.mkdirSync(path.dirname(p), { recursive: true }); fs.appendFileSync(p, line + "\n"); },
    filePath,
  };
}
