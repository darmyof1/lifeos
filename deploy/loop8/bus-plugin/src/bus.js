// The bus core: publish, read, finish. "from" is always the caller the host named.
import { validatePublish, isTest } from "./validate.js";
import { createWriters } from "./writers.js";
import { createDispatcher } from "./dispatcher.js";
import { planCalendar, readJournal, currentEntries } from "./calendar.js";
import { LIMITS, AGENTS } from "./config.js";

const brief = (ev) => ({ event_id: ev.id, type: ev.type, from: ev.from_agent, to: ev.to_agent, item: ev.item, status: ev.status, state: ev.state, request_id: ev.request_id, follows: ev.follows, fields: ev.fields, result: ev.result, time: new Date(ev.ts).toISOString() });

export function createBus({ store, root, wake, now = () => Date.now(), limits = LIMITS }) {
  const writers = createWriters({ store, root });
  const dispatcher = createDispatcher({ store, wake, limits, now });

  async function publish(from, params) {
    const r = await publish0(from, params);
    try { store.logCall(from, "bus_publish", r.ok ? (r.duplicate ? "duplicate" : "ok") : "refused", r.event_id ?? null, r.ok ? null : r.error); } catch { /* logging never blocks a publish */ }
    return r;
  }
  async function publish0(from, params) {
    const v = validatePublish(from, params);
    if (!v.ok) return { ok: false, error: v.error };
    const ev = v.ev;
    // A chief repeating a purchase another agent already published is not a new purchase (one CFO line).
    if (ev.type === "purchase.recorded" && !ev.force_new) {
      const same = store.recentSame({ type: ev.type, item: ev.item, status: ev.status, owner: ev.fields.owner, amount: ev.fields.amount, sinceMs: 10 * 60 * 1000, excludeRequest: ev.request_id ?? "" });
      if (same && same.from_agent !== from) return { ok: true, duplicate: true, event_id: same.id, state: same.state, note: `already recorded by ${same.from_agent} as ${same.id}; nothing more to do. If this is a second real purchase, publish again with new true.` };
    }
    if (ev.type === "purchase.recorded" && ev.status === "paid" && !ev.follows) {
      const planned = store.search({ item: ev.item, status: "planned", type: "purchase.recorded", named: true, limit: 1 })[0];
      if (planned && planned.fields.owner === ev.fields.owner && planned.state === "done") ev.follows = planned.id; // code, not the model, links a payment to its plan
    }
    const pub = store.publish(ev, { deadlineMs: limits.wakeMs * (limits.retries + 1) + 30000 });
    const stored = pub.event;
    if (pub.duplicate) return { ok: true, duplicate: true, event_id: stored.id, state: stored.state, result: stored.result, note: "the same event was already stored; this is the first result" };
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
    if (plan.conflict) {
      const r = await dispatcher.deliver(store.get(ev.id), `A calendar conflict: ${ev.fields.title} ${ev.fields.start} to ${ev.fields.end} overlaps ${plan.conflict.with}. The conflict line is already written. Propose the nearest free slot of the same length.`);
      return { ok: true, event_id: ev.id, state: store.get(ev.id).state, conflict: plan.conflict.with, proposal: r.answer ?? null };
    }
    store.setState(ev.id, "done", { result: { written: true } });
    return { ok: true, event_id: ev.id, state: "done", landed: ["cos/calendar-journal.md"] };
  }

  function read(caller, q = {}) {
    if (!AGENTS.includes(caller)) return { ok: false, error: "unknown caller" };
    const includeTests = q.include_tests === true;
    if (q.view === "calendar") {
      let rows = currentEntries(readJournal(root));
      if (q.from) rows = rows.filter((r) => r.start.slice(0, 10) >= q.from);
      if (q.to) rows = rows.filter((r) => r.start.slice(0, 10) <= q.to);
      if (!includeTests && !q.title) rows = rows.filter((r) => !isTest(r.name));
      if (q.title) rows = rows.filter((r) => r.name === q.title);
      return { ok: true, view: "calendar", entries: rows.map((r) => ({ name: r.name, start: r.start, end: r.end, status: r.status, event_id: r.event })) };
    }
    if (q.view === "spent") {
      if (!q.item) return { ok: false, error: "name the item" };
      const ev = store.search({ item: q.item, type: "purchase.recorded", named: true, limit: 200 }).filter((e) => e.state === "done");
      const paid = ev.filter((e) => e.status === "paid"), planned = ev.filter((e) => e.status === "planned");
      return { ok: true, view: "spent", item: q.item, spent: paid.reduce((a, e) => a + e.fields.amount, 0), currency: paid[0]?.fields.currency ?? planned[0]?.fields.currency ?? null, paid_events: paid.length, planned_not_counted: planned.map((e) => e.fields.amount) };
    }
    const since = q.since_hours ? now() - q.since_hours * 3600 * 1000 : undefined;
    const rows = store.search({ agent: q.agent, item: q.item, status: q.status, type: q.type, since, includeTests, named: !!q.item, limit: Math.min(q.limit ?? 20, 100) });
    return { ok: true, view: "events", count: rows.length, events: rows.map(brief), notices: store.notices(true).length };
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

  // At start: finish unfinished writes without duplicates, then re-wake or fail what was left in flight.
  async function recover() {
    const fixed = writers.recover();
    for (const ev of store.unfinished()) {
      if (!["purchase.recorded", "budget.set", "record.logged"].includes(ev.type)) continue;
      if (store.writesOf(ev.id).length === 0) { if (!(ev.deadline && ev.deadline < now())) continue; writers.plan(ev); writers.run(ev); } // the event was stored but the crash came before its lines were planned
      if (store.writesOf(ev.id).every((w) => w.done)) store.setState(ev.id, "done", { result: { landed: "completed at start" } });
    }
    const swept = await dispatcher.sweep();
    return { writes_completed: fixed, ...swept };
  }
  return { publish, read, finish, recover, store, writers, dispatcher };
}
