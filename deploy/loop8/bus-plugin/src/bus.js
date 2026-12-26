// The bus core: publish, read, finish. "from" is always the caller the host named; the request ID comes from the host when it can.
import fs from "node:fs";
import path from "node:path";
import { validatePublish, isTest } from "./validate.js";
import { createWriters } from "./writers.js";
import { createDispatcher } from "./dispatcher.js";
import { planCalendar, readJournal, currentEntries, inRange } from "./calendar.js";
import { LIMITS, AGENTS, RECORD_FILE } from "./config.js";
import { norm, closest } from "./names.js";

const brief = (ev) => ({ event_id: ev.id, type: ev.type, from: ev.from_agent, to: ev.to_agent, item: ev.item, status: ev.status, state: ev.state, request_id: ev.request_id, follows: ev.follows, fields: ev.fields, result: ev.result, time: new Date(ev.ts).toISOString() });
const PLAIN_FILE = /^[a-z0-9][a-z0-9-]*\.md$/;

export function createBus({ store, root, wake, now = () => Date.now(), limits = LIMITS, notify = null, allowedTypes = null }) {
  const writers = createWriters({ store, root });
  const dispatcher = createDispatcher({ store, wake, limits, now, notify });

  // Topic files: the owner's own index (state/topics.md, "topic | file | columns | date") decides the file; a path is never made from the agent's words.
  function topics(owner) {
    const p = path.join(root, owner, "state", "topics.md");
    if (!fs.existsSync(p)) return [];
    return fs.readFileSync(p, "utf8").split("\n").filter((l) => l.includes("|") && !l.startsWith("#")).map((l) => l.split("|").map((x) => x.trim())).filter((f) => f[0] && f[1]).map((f) => ({ topic: f[0], file: f[1] }));
  }
  function topicFile(owner, topic) {
    const list = topics(owner);
    const hit = list.find((t) => norm(t.topic) === norm(topic));
    if (!hit) return { error: `unknown topic "${String(topic).slice(0, 40)}" for ${owner}`, topics: list.map((t) => t.topic) };
    if (!PLAIN_FILE.test(hit.file)) return { error: `the index of ${owner} names a file that is not a plain file name; ask the CEO to fix topics.md`, topics: list.map((t) => t.topic) };
    return { file: hit.file };
  }

  // The request ID: a woken agent inherits the event's; otherwise the host's newest message ID for this session; otherwise the agent's own.
  function resolveRequest(params, ctx) {
    const sk = ctx?.sessionKey;
    if (sk) {
      const m = /^agent:[a-z]+:bus:(bus-\d+-\d+):/.exec(sk);
      if (m) { const o = store.get(m[1]); if (o) return { request_id: o.request_id, host: o.host_msg === 1, woken: true }; }
      const id = store.latestInbound(sk);
      if (id) return { request_id: "msg:" + id, host: true };
    }
    return { request_id: params?.request_id ?? null, host: false, woken: !!(sk && /^agent:[a-z]+:bus:/.test(sk)) };
  }

  async function publish(from, params, ctx = {}) {
    const r = await publish0(from, params, ctx);
    try { store.logCall(from, "bus_publish", r.ok ? (r.duplicate ? "duplicate" : "ok") : "refused", r.event_id ?? null, r.ok ? null : r.error); } catch { /* logging never blocks a publish */ }
    return r;
  }
  async function publish0(from, params, ctx) {
    const rq = resolveRequest(params, ctx);
    const v = validatePublish(from, { ...(params ?? {}), request_id: rq.request_id });
    if (!v.ok) return { ok: false, error: v.error };
    const ev = v.ev; ev.host_msg = rq.host; ev.woken = rq.woken === true;
    if (allowedTypes && !allowedTypes.includes(ev.type)) return { ok: false, error: `${ev.type} is not on the bus yet (allowed now: ${allowedTypes.join(", ")}); do it the old way` };
    if (ev.type === "record.logged" && ev.fields.topic) {
      const t = topicFile(ev.fields.owner, ev.fields.topic);
      if (t.error) return { ok: false, error: t.error, topics: t.topics };
      ev.fields.file = t.file;
    }
    // Another agent already published the same purchase (same price, owner, item) a moment ago. When both come from different CEO messages
    // the host's message IDs say so and nothing is held back; when code cannot tell, it is treated as a repeat and the agent must say so.
    if (ev.type === "purchase.recorded" && !ev.new) {
      const same = store.recentSame({ type: ev.type, item: ev.item, status: ev.status, owner: ev.fields.owner, amount: ev.fields.amount, sinceMs: 10 * 60 * 1000, excludeRequest: ev.request_id ?? "" });
      if (same && same.from_agent !== from && !(ev.host_msg && same.host_msg === 1)) {
        return { ok: true, duplicate: true, event_id: same.id, state: same.state, tell_ceo: `This purchase was already recorded by ${same.from_agent} a moment ago (${same.id}), so nothing new was written. Tell the CEO that it counted as the same purchase; if it was a second real purchase, publish again with new true.`, note: "already recorded; nothing more to do" };
      }
    }
    if (ev.type === "purchase.recorded" && ev.status === "paid" && !ev.follows) {
      const planned = store.search({ item: ev.item, status: "planned", type: "purchase.recorded", named: true, limit: 1 })[0];
      if (planned && planned.fields.owner === ev.fields.owner && planned.state === "done") ev.follows = planned.id; // code, not the model, links a payment to its plan
    }
    if (ev.type === "purchase.recorded" && ["corrected", "refunded"].includes(ev.status) && !ev.follows) {
      const paid = store.search({ item: ev.item, status: "paid", type: "purchase.recorded", named: true, limit: 1 })[0];
      if (!paid) return { ok: false, error: `no paid purchase of "${ev.item}" to ${ev.status === "corrected" ? "correct" : "refund"}; closest: ${closest(ev.item, store.itemNames()).join(", ") || "none"}` };
      ev.follows = paid.id;
    }
    const pub = store.publish(ev, { deadlineMs: limits.wakeMs * (limits.retries + 1) + 30000 });
    const stored = pub.event;
    if (pub.duplicate) return { ok: true, duplicate: true, event_id: stored.id, state: stored.state, result: stored.result, tell_ceo: "This exact event was already stored from this message, so nothing new was written; the first result stands.", note: "the same event was already stored; this is the first result" };
    try {
      if (["purchase.recorded", "budget.set", "record.logged"].includes(ev.type)) return finishWrites(stored);
      if (ev.type === "calendar.requested") return await calendar(stored);
      if (ev.type === "question.asked") { const r = await dispatcher.deliver(stored); return r.ok ? { ok: true, event_id: stored.id, state: "done", answer: r.answer } : { ok: false, event_id: stored.id, error: r.error, state: "failed" }; }
    } catch (e) {
      return { ok: false, event_id: stored.id, state: store.get(stored.id).state, error: `not recorded: ${String(e.message).slice(0, 120)}. The bus completes it at the next start, do not say it is recorded.` };
    }
    return { ok: false, error: "unhandled type" };
  }

  function finishWrites(ev) {
    writers.plan(ev);
    const all = writers.run(ev);
    if (!all) throw new Error("a line is missing");
    store.setState(ev.id, "done", { result: { landed: store.writesOf(ev.id).map((w) => `${w.agent}/${w.file}`) } });
    return { ok: true, event_id: ev.id, state: "done", landed: store.writesOf(ev.id).map((w) => `${w.agent}/${w.file}`), follows: ev.follows ?? undefined };
  }

  async function calendar(ev) {
    const plan = planCalendar(ev, root);
    if (plan.error) { store.setState(ev.id, "failed", { reason: plan.error }); return { ok: false, event_id: ev.id, error: plan.error }; }
    store.tx(() => { for (const l of plan.lines) store.addWrite(ev.id, l.tag, l.agent, l.file, l.line); });
    writers.run(ev);
    const note = ev.fields.note ?? undefined;
    if (plan.conflict) {
      const r = await dispatcher.deliver(store.get(ev.id), `A calendar conflict: ${ev.fields.title} ${ev.fields.start} to ${ev.fields.end} overlaps ${plan.conflict.with}. The conflict line is already written. Propose the nearest free slot of the same length.`);
      return { ok: true, event_id: ev.id, state: store.get(ev.id).state, conflict: plan.conflict.with, proposal: r.answer ?? null, note };
    }
    store.setState(ev.id, "done", { result: { written: true } });
    return { ok: true, event_id: ev.id, state: "done", landed: ["cos/calendar-journal.md"], note, start: ev.fields.start, end: ev.fields.end };
  }

  // Read-only search over the old state files (lines written before the bus). Bus lines (they carry "event: bus-") are found through the store instead.
  function searchOld(q, agent) {
    const words = norm(q).split(" ").filter(Boolean); if (!words.length) return [];
    const out = [];
    for (const a of AGENTS.filter((x) => !agent || x === agent)) {
      const dir = path.join(root, a, "state"); if (!fs.existsSync(dir)) continue;
      for (const f of fs.readdirSync(dir).filter((x) => x.endsWith(".md") && !x.startsWith("send-log"))) {
        for (const l of fs.readFileSync(path.join(dir, f), "utf8").split("\n")) {
          if (!l.trim() || l.startsWith("#") || l.includes("event: bus-")) continue;
          if (words.every((w) => l.toLowerCase().includes(w))) out.push({ agent: a, file: f, line: l.slice(0, 240), source: "before the bus" });
          if (out.length >= 20) return out;
        }
      }
    }
    return out;
  }

  function read(caller, q = {}) {
    if (!AGENTS.includes(caller)) return { ok: false, error: "unknown caller" };
    const includeTests = q.include_tests === true;
    if (q.view === "search") {
      if (!q.q) return { ok: false, error: "give q, the words to look for" };
      return { ok: true, view: "search", matches: searchOld(q.q, q.agent) };
    }
    if (q.view === "told") {   // what the CEO told an agent: events made in that agent's own CEO session, and what the COO took for that agent's area
      if (!AGENTS.includes(q.agent)) return { ok: false, error: "name the agent (coo, cos, cho, cfo or clo)" };
      const rows = store.search({ item: q.item, includeTests, named: !!q.item, limit: 200 }).filter((e) => e.type !== "question.asked" && !e.woken && (e.from_agent === q.agent || (e.from_agent === "coo" && (e.fields.owner === q.agent || e.to_agent === q.agent))));
      return { ok: true, view: "told", agent: q.agent, count: rows.length, told: rows.slice(0, 5).map((e) => ({ ...brief(e), told_via: e.from_agent === q.agent ? "the CEO told " + q.agent + " directly" : "the CEO told the COO, for " + q.agent })) };
    }
    if (q.view === "calendar") {
      let rows = inRange(currentEntries(readJournal(root)), q.from, q.to);
      if (!includeTests && !q.title) rows = rows.filter((r) => !isTest(r.name));
      if (q.title) rows = rows.filter((r) => norm(r.name) === norm(q.title) || norm(r.name).includes(norm(q.title)));
      return { ok: true, view: "calendar", entries: rows.map((r) => ({ name: r.name, start: r.start, end: r.end, status: r.status, event_id: r.event })) };
    }
    if (q.view === "spent") {
      if (!q.item) return { ok: false, error: "name the item" };
      const ev = store.search({ item: q.item, type: "purchase.recorded", named: true, limit: 200 }).filter((e) => e.state === "done");
      if (!ev.length) return { ok: true, view: "spent", item: q.item, found: false, closest: closest(q.item, store.itemNames()), note: "no purchase of that name; ask the CEO which one, never add different items together" };
      // paid adds; a correction replaces the amount of the paid event it follows; a refund takes its amount off. Planned is never spent.
      const inOrder = [...ev].sort((a, b) => a.seq - b.seq), amounts = new Map(); let refunded = 0;
      for (const e of inOrder) { if (e.status === "paid") amounts.set(e.id, e.fields.amount); else if (e.status === "corrected" && amounts.has(e.follows)) amounts.set(e.follows, e.fields.amount); else if (e.status === "refunded") refunded += e.fields.amount; }
      const planned = ev.filter((e) => e.status === "planned"), paid = ev.filter((e) => e.status === "paid");
      return { ok: true, view: "spent", item: ev[0].item, found: true, spent: [...amounts.values()].reduce((a, x) => a + x, 0) - refunded, currency: ev.find((e) => e.status !== "planned")?.fields.currency ?? planned[0]?.fields.currency ?? null, paid_events: paid.length, refunded, planned_not_counted: planned.map((e) => e.fields.amount) };
    }
    const since = q.since_hours ? now() - q.since_hours * 3600 * 1000 : undefined;
    const rows = store.search({ agent: q.agent, item: q.item, status: q.status, type: q.type, since, includeTests, named: !!q.item, limit: Math.min(q.limit ?? 20, 100) });
    const out = { ok: true, view: "events", count: rows.length, events: rows.map(brief), notices: store.notices(true).length };
    if (q.item && !rows.length) { out.found = false; out.closest = closest(q.item, store.itemNames()); }
    return out;
  }

  function finish(caller, params) {
    const ev = store.get(params?.event_id);
    if (!ev) return { ok: false, error: "no such event" };
    if (ev.to_agent !== caller) return { ok: false, error: `this event is for ${ev.to_agent}, not you` };
    if (!["accepted", "delivered"].includes(ev.state)) return { ok: true, state: ev.state, note: "already closed" };
    const result = String(params.result ?? "").slice(0, 1500);
    if (!result.trim()) return { ok: false, error: "give a short result" };
    store.setState(ev.id, "done", { result: { answer: result, via: "bus_finish" } });
    return { ok: true, state: "done", event_id: ev.id };
  }

  // At start: finish unfinished writes without duplicates, close calendar events whose line is already written (no wake of the CoS),
  // then re-wake or fail what was left in flight.
  async function recover() {
    const fixed = writers.recover();
    for (const ev of store.unfinished()) {
      const stale = ev.deadline && ev.deadline < now();
      if (ev.type === "calendar.requested") {
        if (store.writesOf(ev.id).length === 0) {
          if (!stale) continue;
          const plan = planCalendar(ev, root); if (plan.error) continue;
          store.tx(() => { for (const l of plan.lines) store.addWrite(ev.id, l.tag, l.agent, l.file, l.line); });
          writers.run(ev);
        }
        if (store.writesOf(ev.id).every((w) => w.done)) store.setState(ev.id, "done", { result: { written: true, closed: "at start" } });
        continue;
      }
      if (!["purchase.recorded", "budget.set", "record.logged"].includes(ev.type)) continue;
      if (store.writesOf(ev.id).length === 0) { if (!stale) continue; writers.plan(ev); writers.run(ev); } // stored, but the crash came before its lines were planned
      if (store.writesOf(ev.id).every((w) => w.done)) store.setState(ev.id, "done", { result: { landed: "completed at start" } });
    }
    const swept = await dispatcher.sweep();
    return { writes_completed: fixed, ...swept };
  }
  return { publish, read, finish, recover, topics, store, writers, dispatcher };
}
