// The bus core: publish, read, finish. "from" is always the caller the host named; the request ID comes from the host when it can.
import fs from "node:fs";
import path from "node:path";
import { validatePublish, isTest } from "./validate.js";
import { createWriters, parseColumns, columnsFit } from "./writers.js";
import { createDispatcher } from "./dispatcher.js";
import { planCalendar, readJournal, currentEntries, inRange } from "./calendar.js";
import { LIMITS, AGENTS, RECORD_FILE } from "./config.js";
import { norm, closest } from "./names.js";

const brief = (ev) => ({ event_id: ev.id, type: ev.type, from: ev.from_agent, to: ev.to_agent, item: ev.item, status: ev.status, state: ev.state, request_id: ev.request_id, follows: ev.follows, fields: ev.fields, result: ev.result, time: new Date(ev.ts).toISOString() });
const PLAIN_FILE = /^[a-z0-9][a-z0-9-]*\.md$/;
export const ALERT_TEXT = "LifeOS: a record needs checking";   // generic on purpose: no item, amount or ID

export function createBus({ store, root, wake, now = () => Date.now(), limits = LIMITS, notify = null, allowedTypes = null, alert = null }) {
  const writers = createWriters({ store, root });
  let alertFn = alert;   // the phone alert: ONE generic text, sent once per failed event or missing line; a failing alert never blocks anything
  const setAlert = (fn) => { alertFn = fn; };
  const notifyAll = async (n) => {
    if (notify) { try { await notify(n); } catch { /* the notice row stays */ } }
    if (alertFn) { try { await alertFn(ALERT_TEXT); } catch { /* a failed alert never blocks */ } }
  };
  const dispatcher = createDispatcher({ store, wake, limits, now, notify: notifyAll });

  // Topic files: the owner's own index (state/topics.md, "topic | file | columns | date") decides the file; a path is never made from the agent's words.
  function topics(owner) {
    const p = path.join(root, owner, "state", "topics.md");
    if (!fs.existsSync(p)) return [];
    return fs.readFileSync(p, "utf8").split("\n").filter((l) => l.includes("|") && !l.startsWith("#")).map((l) => l.split("|").map((x) => x.trim())).filter((f) => f[0] && f[1]).map((f) => ({ topic: f[0], file: f[1].replace(/^state\//, ""), columns: f[2] ?? "" }));   // the live index writes state/<file>
  }
  // kind "purchase": the topic's columns must hold an item, an amount and an event ID, or the purchase would not fit the file.
  function topicFile(owner, topic, kind = "record") {
    const list = topics(owner);
    const names = kind === "purchase" ? list.filter((t) => PLAIN_FILE.test(t.file) && columnsFit(parseColumns(t.columns))).map((t) => t.topic) : list.map((t) => t.topic);
    const hit = list.find((t) => norm(t.topic) === norm(topic));
    if (!hit) return { error: `unknown topic "${String(topic).slice(0, 40)}" for ${owner}`, topics: names };
    if (!PLAIN_FILE.test(hit.file)) return { error: `the index of ${owner} names a file the bus cannot write (only plain .md files); leave the topic out`, topics: names };
    if (kind === "purchase" && !columnsFit(parseColumns(hit.columns))) return { error: `the columns of topic "${hit.topic}" do not fit a purchase (it needs item, amount and event ID columns); leave the topic out`, topics: names };
    return { file: hit.file, columns: hit.columns };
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
    if ((ev.type === "record.logged" || ev.type === "purchase.recorded") && ev.fields.topic) {
      const t = topicFile(ev.fields.owner, ev.fields.topic, ev.type === "purchase.recorded" ? "purchase" : "record");
      if (t.error) return { ok: false, error: t.error, topics: t.topics };
      ev.fields.file = t.file; if (ev.type === "purchase.recorded") ev.fields.columns = t.columns;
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
          if (!l.trim() || l.startsWith("#") || /bus-\d{14}-\d{4}/.test(l)) continue;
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
    if (q.view === "topics") {   // the owner's topic files a purchase can go to (columns fit) and all its topics
      if (!["cho", "clo", "cfo"].includes(q.agent)) return { ok: false, error: "set agent to the owner (cho, clo or cfo)" };
      const all = topics(q.agent);
      return { ok: true, view: "topics", owner: q.agent, purchase_topics: all.filter((t) => PLAIN_FILE.test(t.file) && columnsFit(parseColumns(t.columns))).map((t) => t.topic), other_topics: all.filter((t) => !(PLAIN_FILE.test(t.file) && columnsFit(parseColumns(t.columns)))).map((t) => t.topic) };
    }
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
      // One total per currency: DOP and USD are never added together.
      const inOrder = [...ev].sort((a, b) => a.seq - b.seq), paidNow = new Map(), totals = {};
      for (const e of inOrder) {
        if (e.status === "paid") paidNow.set(e.id, { amount: e.fields.amount, currency: e.fields.currency });
        else if (e.status === "corrected" && paidNow.has(e.follows)) paidNow.set(e.follows, { amount: e.fields.amount, currency: e.fields.currency });
      }
      for (const v of paidNow.values()) totals[v.currency] = (totals[v.currency] ?? 0) + v.amount;
      for (const e of inOrder) if (e.status === "refunded") totals[e.fields.currency] = (totals[e.fields.currency] ?? 0) - e.fields.amount;
      const planned = ev.filter((e) => e.status === "planned"), paid = ev.filter((e) => e.status === "paid");
      const cur = Object.keys(totals);
      return { ok: true, view: "spent", item: ev[0].item, found: true, totals, spent: cur.length === 1 ? totals[cur[0]] : null, currency: cur.length === 1 ? cur[0] : null, note: cur.length > 1 ? "more than one currency: give one total per currency, never add them" : undefined, paid_events: paid.length, planned_not_counted: planned.map((e) => e.fields.amount) };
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
  // The 15-second check: every line the bus wrote must still be in its file exactly once. A missing or doubled line is reported once (a notice row,
  // the notice recorder and one generic phone alert). The bus never puts a lost line back by itself: someone must look at why it was lost.
  async function verify() {
    const r = writers.verify(), now_ = new Set();
    for (const [kind, list] of [["missing", r.missing], ["doubled", r.doubled]]) {
      for (const x of list) {
        now_.add(`${x.event_id}|${x.tag}|${kind}`);
        if (store.markProblem(x.event_id, x.tag, kind)) {
          const text = `A bus line is ${kind}: event ${x.event_id}, ${x.agent}/${x.file}. The event says done; an agent may have rewritten the file from an older copy. Nothing was put back.`;
          store.addNotice(`${x.event_id}#${kind}${x.tag}`, text); await notifyAll({ event_id: x.event_id, text });
        }
      }
    }
    for (const p of store.problems()) if (!now_.has(`${p.event_id}|${p.tag}|${p.kind}`)) store.clearProblem(p.event_id, p.tag, p.kind);
    return r;
  }
  return { publish, read, finish, recover, verify, setAlert, topics, store, writers, dispatcher };
}
