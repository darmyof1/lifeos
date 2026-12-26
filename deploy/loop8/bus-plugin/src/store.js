// The bus store: one event table (only the state column ever changes), a history table with every state change,
// pending writes (so a crash between two lines can be completed without a duplicate), and notices for the CEO.
import { DatabaseSync } from "node:sqlite";
import { createHash } from "node:crypto";

export function openStore(path, { now = () => Date.now() } = {}) {
  const db = new DatabaseSync(path);
  db.exec(`pragma journal_mode = wal; pragma busy_timeout = 15000;
    create table if not exists events (
      seq integer primary key autoincrement, id text unique not null, request_id text not null, ts integer not null,
      from_agent text not null, to_agent text, type text not null, item text, status text, follows text,
      fields_json text not null, state text not null, reason text, result_json text, test integer not null default 0,
      dedupe_key text unique not null, base_key text not null default '', item_norm text, host_msg integer not null default 0, woken integer not null default 0, attempts integer not null default 0, deadline integer);
    create table if not exists inbound (session_key text primary key, message_id text not null, ts integer not null);
    create table if not exists history (hid integer primary key autoincrement, event_id text not null, ts integer not null, state text not null, note text);
    create table if not exists writes (event_id text not null, tag text not null default '', agent text not null, file text not null, line text not null, done integer not null default 0, primary key (event_id, tag));
    create table if not exists calls (cid integer primary key autoincrement, ts integer not null, from_agent text not null, tool text not null, outcome text not null, event_id text, detail text);
    create table if not exists missing (event_id text not null, tag text not null default '', kind text not null, ts integer not null, primary key (event_id, tag, kind));
    create table if not exists notices (nid integer primary key autoincrement, event_id text unique not null, ts integer not null, text text not null, shown integer not null default 0);`);
  const tx = (fn) => { db.exec("begin immediate"); try { const r = fn(); db.exec("commit"); return r; } catch (e) { db.exec("rollback"); throw e; } };
  const row = (r) => (r ? { ...r, fields: JSON.parse(r.fields_json), result: r.result_json ? JSON.parse(r.result_json) : null } : null);
  const ymd = (t) => new Date(t).toISOString().replace(/[-:T]/g, "").slice(0, 14);
  const norm = (s) => String(s ?? "").toLowerCase().replace(/\s*\([^)]*\)\s*$/, "").trim().replace(/\s+/g, " ");   // "tea set (second one)" is the item "tea set"
  const keyOf = (ev) => createHash("sha256").update([ev.request_id, ev.type, norm(ev.item), ev.status ?? "", ev.fields?.owner ?? "", ev.fields?.amount ?? "", ev.fields?.currency ?? "", ev.type === "question.asked" ? ev.fields.question : ev.type === "calendar.requested" ? ev.fields.start + "|" + ev.fields.end : ev.type === "record.logged" ? ev.fields.note + "|" + (ev.fields.file ?? "") : ""].join("|")).digest("hex");
  const hist = (id, state, note) => db.prepare("insert into history (event_id, ts, state, note) values (?,?,?,?)").run(id, now(), state, note ?? null);
  const api = {
    db, tx,
    // Stores an event once. The same request ID, type, item and status returns the first event (duplicate:true).
    publish(ev, { deadlineMs = 120000 } = {}) {
      return tx(() => {
        const t = now();
        const requestId = ev.request_id ?? `auto-${t}-${Math.floor(Math.random() * 1e6)}`;
        const probe = { ...ev, request_id: requestId };
        const base = keyOf(probe);
        // new:true is a second real event: it adds the number of earlier events of the same kind to the key
        const key = ev.new ? base + "|new:" + (db.prepare("select count(*) c from events where base_key = ?").get(base).c) : base;
        const old = db.prepare("select * from events where dedupe_key = ?").get(key);
        if (old) return { event: row(old), duplicate: true };
        const n = (db.prepare("select coalesce(max(seq),0) + 1 as n from events").get().n);
        const id = `bus-${ymd(t)}-${String(n).padStart(4, "0")}`;
        db.prepare("insert into events (id, request_id, ts, from_agent, to_agent, type, item, status, follows, fields_json, state, test, dedupe_key, base_key, item_norm, host_msg, woken, deadline) values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)")
          .run(id, requestId, t, ev.from, ev.to, ev.type, ev.item, ev.status, ev.follows, JSON.stringify(ev.fields), "accepted", ev.test, key, base, norm(ev.item), ev.host_msg ? 1 : 0, ev.woken ? 1 : 0, t + deadlineMs);
        hist(id, "accepted", null);
        return { event: row(db.prepare("select * from events where id = ?").get(id)), duplicate: false };
      });
    },
    get: (id) => row(db.prepare("select * from events where id = ?").get(id)),
    // The only edit an event ever gets: its state (and reason/result with it). Every change is also written to history.
    setState(id, state, { reason = null, result = null, attempts = null, deadline = null } = {}) {
      return tx(() => {
        db.prepare("update events set state = ?, reason = coalesce(?, reason), result_json = coalesce(?, result_json), attempts = coalesce(?, attempts), deadline = coalesce(?, deadline) where id = ?")
          .run(state, reason, result === null ? null : JSON.stringify(result), attempts, deadline, id);
        hist(id, state, reason);
      });
    },
    // Atomic claim: only one process can take an event whose limit has passed (the plugin may be loaded in more than one process).
    claim(id, oldDeadline, newDeadline) { return db.prepare("update events set deadline = ? where id = ? and deadline = ? and state in ('accepted','delivered')").run(newDeadline, id, oldDeadline).changes === 1; },
    logCall: (from_agent, tool, outcome, event_id = null, detail = null) => db.prepare("insert into calls (ts, from_agent, tool, outcome, event_id, detail) values (?,?,?,?,?,?)").run(now(), String(from_agent), tool, outcome, event_id, detail ? String(detail).slice(0, 160) : null),
    history: (id) => db.prepare("select ts, state, note from history where event_id = ? order by hid").all(id),
    unfinished: () => db.prepare("select * from events where state in ('accepted','delivered') order by seq").all().map(row),
    recentSame({ type, item, status, owner, amount, sinceMs, excludeRequest }) {
      const rows = db.prepare("select * from events where type = ? and item_norm = ? and status = ? and ts >= ? and request_id != ? and state != 'failed' order by seq").all(type, norm(item), status, now() - sinceMs, excludeRequest);
      return rows.map(row).find((r) => r.fields.owner === owner && r.fields.amount === amount) ?? null;
    },
    search({ agent, item, status, type, since, includeTests = false, named = false, limit = 50 } = {}) {
      let q = "select * from events where 1=1"; const a = [];
      if (agent) { q += " and (from_agent = ? or to_agent = ?)"; a.push(agent, agent); }
      if (item) { q += " and item_norm = ?"; a.push(norm(item)); }
      if (status) { q += " and status = ?"; a.push(status); }
      if (type) { q += " and type = ?"; a.push(type); }
      if (since) { q += " and ts >= ?"; a.push(since); }
      if (!includeTests && !named) q += " and test = 0";
      q += " order by seq desc limit ?"; a.push(limit);
      return db.prepare(q).all(...a).map(row);
    },
    // every line the bus wrote (done = 1) so the check can compare it with its file
    doneWrites: () => db.prepare("select w.* from writes w join events e on e.id = w.event_id where w.done = 1 and e.state = 'done' order by w.rowid").all(),
    // a problem line is remembered once, so it alerts once; when it is fine again the memory is cleared and a new loss alerts again
    markProblem: (event_id, tag, kind) => db.prepare("insert or ignore into missing (event_id, tag, kind, ts) values (?,?,?,?)").run(event_id, tag, kind, now()).changes === 1,
    problems: () => db.prepare("select event_id, tag, kind from missing").all(),
    clearProblem: (event_id, tag, kind) => db.prepare("delete from missing where event_id = ? and tag = ? and kind = ?").run(event_id, tag, kind),
    addWrite: (event_id, tag, agent, file, line) => db.prepare("insert or ignore into writes (event_id, tag, agent, file, line) values (?,?,?,?,?)").run(event_id, tag, agent, file, line),
    writesOf: (event_id) => db.prepare("select * from writes where event_id = ? order by rowid").all(event_id),
    pendingWrites: () => db.prepare("select * from writes where done = 0 order by rowid").all(),
    markWrite: (event_id, tag) => db.prepare("update writes set done = 1 where event_id = ? and tag = ?").run(event_id, tag),
    // One notice per event: returns true only the first time.
    addNotice: (event_id, text) => db.prepare("insert or ignore into notices (event_id, ts, text) values (?,?,?)").run(event_id, now(), text).changes === 1,
    recordInbound: (session_key, message_id) => db.prepare("insert into inbound (session_key, message_id, ts) values (?,?,?) on conflict(session_key) do update set message_id = excluded.message_id, ts = excluded.ts").run(session_key, String(message_id), now()),
    latestInbound: (session_key) => db.prepare("select message_id from inbound where session_key = ?").get(session_key)?.message_id ?? null,
    norm,
    itemNames: () => db.prepare("select item, max(seq) s from events where item is not null and type in ('purchase.recorded','record.logged','budget.set') group by item_norm order by s desc").all().map((r) => r.item),
    notices: (onlyUnshown = false) => db.prepare(`select * from notices ${onlyUnshown ? "where shown = 0" : ""} order by nid`).all(),
    counts: () => ({ events: db.prepare("select count(*) c from events").get().c, unfinished: db.prepare("select count(*) c from events where state in ('accepted','delivered')").get().c, failed: db.prepare("select count(*) c from events where state = 'failed'").get().c, notices: db.prepare("select count(*) c from notices").get().c }),
    close: () => db.close(),
  };
  return api;
}
