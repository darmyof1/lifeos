// Field checks. Every error is short and says what to correct. Refuses card-like and token-like values.
import { AGENTS, TYPES, ITEM_STATUS, OWNER_FILE, mayRequest } from "./config.js";

const CARD = /\b(?:\d[ -]?){13,19}\b/g;
const luhn = (digits) => { let s = 0, d = false; for (let i = digits.length - 1; i >= 0; i--) { let n = +digits[i]; if (d) { n *= 2; if (n > 9) n -= 9; } s += n; d = !d; } return s % 10 === 0; };
const cardLike = (s) => (s.match(CARD) ?? []).some((m) => { const dg = m.replace(/\D/g, ""); return dg.length >= 13 && dg.length <= 19 && luhn(dg); });
const TOKEN = /(xox[abprs]-|sk-[A-Za-z0-9]{10,}|ghp_[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{12,}|[A-Za-z0-9+/_-]{40,}={0,2}|password\s*[:=]|passwd\s*[:=]|api[_ -]?key\s*[:=])/i;

export function secretLike(value) {
  const s = typeof value === "string" ? value : JSON.stringify(value ?? "");
  return cardLike(s) || TOKEN.test(s);
}
const isDay = (s) => /^\d{4}-\d{2}-\d{2}$/.test(s);
const addMinutes = (s, m) => { const d = new Date(s.replace(" ", "T") + ":00Z"); d.setUTCMinutes(d.getUTCMinutes() + m); return d.toISOString().slice(0, 16).replace("T", " "); };
const addDays = (s, n) => { const d = new Date(s + "T00:00:00Z"); d.setUTCDate(d.getUTCDate() + n); return d.toISOString().slice(0, 10); };
const isTime = (s) => /^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$/.test(s);
export const isTest = (item) => typeof item === "string" && item.toLowerCase().startsWith("test-");

// from = the caller the HOST named (never a model field). Returns { ok:true, ev } or { ok:false, error }.
export function validatePublish(from, p) {
  const bad = (error) => ({ ok: false, error });
  if (!AGENTS.includes(from)) return bad("unknown sender: the host did not name one of the five agents");
  if (!p || typeof p !== "object") return bad("send an object with type and the fields for that type");
  if (!TYPES.includes(p.type)) return bad(`unknown type "${String(p.type).slice(0, 40)}": use one of ${TYPES.join(", ")}`);
  const { moves, follows, request_id, ...scan } = p; // event IDs and request IDs are made by code or copied from it: not scanned
  if (secretLike(scan) || secretLike(String(request_id ?? ""))) return bad("refused: the event looks like it holds a card number, password or token; leave it out");
  if (p.to !== undefined && !AGENTS.includes(p.to)) return bad(`unknown agent "${String(p.to).slice(0, 20)}": use one of ${AGENTS.join(", ")}`);
  const ev = { type: p.type, from, to: p.to ?? null, request_id: p.request_id ? String(p.request_id).slice(0, 60) : null, item: p.item ? String(p.item).trim().replace(/\s+/g, " ").slice(0, 120) : null, status: p.status ?? null, follows: p.follows ?? null, fields: {}, new: p.new === true };
  const need = (k) => (p[k] === undefined || p[k] === null || p[k] === "" ? `missing ${k}` : null);
  let e;
  switch (p.type) {
    case "purchase.recorded": {
      if (!p.owner && (from === "clo" || from === "cho")) p = { ...p, owner: from }; // a chief told directly owns the purchase unless it says otherwise
      e = need("item") || need("status") || need("amount") || need("owner");
      if (e) return bad(e + " (purchase.recorded needs item, status planned or paid, amount, currency, owner clo or cho)");
      if (!ITEM_STATUS.includes(p.status)) return bad("status must be planned, paid, corrected (a corrected amount for an item already paid) or refunded (money back)");
      if (!["clo", "cho"].includes(p.owner)) return bad("owner must be clo or cho (the chief that owns the item)");
      if (!(Number(p.amount) > 0)) return bad("amount must be a number above 0");
      ev.to = "cfo"; ev.fields = { amount: Number(p.amount), currency: String(p.currency || "DOP").toUpperCase().slice(0, 4), owner: p.owner, note: p.note ? String(p.note).slice(0, 200) : null, topic: p.topic ? String(p.topic).slice(0, 60) : null };
      const o = mayRequest(from, p.type, p.owner); if (o) return bad(o);
      break;
    }
    case "budget.set": {
      e = need("item") || need("amount");
      if (e) return bad(e + " (budget.set needs item, amount, currency, reason)");
      if (!(Number(p.amount) > 0)) return bad("amount must be a number above 0");
      ev.to = "cfo"; ev.status = "set"; ev.fields = { amount: Number(p.amount), currency: String(p.currency || "DOP").toUpperCase().slice(0, 4), reason: p.reason ? String(p.reason).slice(0, 200) : "" };
      const o = mayRequest(from, p.type); if (o) return bad(o);
      break;
    }
    case "record.logged": {
      e = need("owner") || need("item");
      if (e) return bad(e + " (record.logged needs owner cho, clo or cfo, item, and a note)");
      if (!OWNER_FILE[p.owner]) return bad("owner must be cho, clo or cfo");
      const o = mayRequest(from, p.type, p.owner); if (o) return bad(o);
      ev.to = p.owner; ev.fields = { owner: p.owner, topic: p.topic ? String(p.topic).slice(0, 60) : null, note: p.note ? String(p.note).slice(0, 300) : "", amount: p.amount ?? null, currency: p.currency ?? null };
      break;
    }
    case "calendar.requested": {
      e = need("title") || need("start");
      if (e) return bad(e + " (calendar.requested needs title and start as YYYY-MM-DD HH:MM; end is optional for an appointment, all_day true for whole days)");
      if (p.delete === true || /^delete/i.test(String(p.action || ""))) return bad("refused: deletes need the CEO's approval and are not done on the bus");
      let start = String(p.start), end = p.end ? String(p.end) : null, note = null;
      if (p.all_day === true) {
        if (!isDay(start.slice(0, 10)) || (end && !isDay(end.slice(0, 10)))) return bad("all_day entries need start (and end) as YYYY-MM-DD");
        const last = end ? end.slice(0, 10) : start.slice(0, 10);
        if (last < start.slice(0, 10)) return bad("end must not be before start");
        end = addDays(last, 1) + " 00:00"; start = start.slice(0, 10) + " 00:00"; // all-day entries end at 00:00 of the day after the last day
      } else {
        if (!isTime(start)) return bad("start must look like 2027-01-19 14:00 (add all_day true for a whole day)");
        if (!end) { end = addMinutes(start, 60); note = `no end time was given, so one hour was used (${start.slice(11)} to ${end.slice(11)}); tell the CEO that`; }
        else if (!isTime(end)) return bad("end must look like 2027-01-19 15:00");
        if (end <= start) return bad("end must be after start");
      }
      ev.to = "cos"; ev.item = ev.item ?? String(p.title).trim().slice(0, 120); ev.status = p.moves ? "moved" : "written";
      ev.fields = { title: String(p.title).slice(0, 120), start, end, moves: p.moves ?? null, block: p.block === "busy" ? "busy" : null, private: p.private === true, ceo_words: p.ceo_words ? String(p.ceo_words).slice(0, 200) : null, note };
      break;
    }
    case "question.asked": {
      e = need("to") || need("question");
      if (e) return bad(e + " (question.asked needs to, and the question)");
      ev.fields = { question: String(p.question).slice(0, 500) };
      ev.item = ev.item ?? null;
      break;
    }
  }
  ev.test = isTest(ev.item) || isTest(ev.fields?.title) ? 1 : 0;
  return { ok: true, ev };
}
