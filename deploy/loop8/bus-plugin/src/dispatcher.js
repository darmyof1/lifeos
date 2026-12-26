// Dispatcher: wakes an agent in its own new session per event, retries at most twice, enforces a time limit, then marks the
// event failed with one notice due to the CEO (in scratch: a row in the notices table, no message is sent).
import { LIMITS } from "./config.js";

export function createDispatcher({ store, wake, limits = LIMITS, now = () => Date.now(), notify = null }) {
  // One notice per failed event: stored once, then handed to the send function (in scratch a recorder, never a Slack message).
  async function fail(ev, reason, text) {
    store.setState(ev.id, "failed", { reason });
    if (store.addNotice(ev.id, text) && notify) { try { await notify({ event_id: ev.id, text }); } catch { /* the notice row stays; the send is retried by nobody */ } }
  }
  const text = (ev, extra = "") => `Bus event ${ev.id} (request ${ev.request_id}) from ${ev.from_agent}: ${ev.type}${ev.item ? " for " + ev.item : ""}. ${ev.type === "question.asked" ? "Question: " + ev.fields.question : extra} Answer in your final message in plain words, and close the event with bus_finish (event_id ${ev.id}, result).`;
  async function deliver(ev, extra = "") {
    const tries = limits.retries + 1;
    let lastError = "no answer";
    for (let n = ev.attempts ?? 0; n < tries; n += 1) {
      store.setState(ev.id, "delivered", { attempts: n + 1, deadline: now() + limits.wakeMs });
      try {
        const r = await Promise.race([
          wake({ agent: ev.to_agent, sessionKey: `agent:${ev.to_agent}:bus:${ev.id}:${n + 1}`, message: text(ev, extra), timeoutMs: limits.wakeMs }),
          new Promise((_, rej) => { const t = setTimeout(() => rej(new Error("time limit")), limits.wakeMs); t.unref?.(); }),
        ]);
        if (r && r.ok && String(r.text ?? "").trim()) {
          const cur = store.get(ev.id);
          if (cur.state !== "done") store.setState(ev.id, "done", { result: { answer: String(r.text).slice(0, 1500), via: "final-answer" } });
          return { ok: true, state: "done", answer: String(r.text).slice(0, 1500) };
        }
        lastError = r && r.error ? String(r.error).slice(0, 120) : "empty answer";
      } catch (e) { lastError = String(e.message).slice(0, 120); }
    }
    await fail(ev, `${lastError} after ${tries} tries`, `The bus could not deliver ${ev.type} ${ev.item ?? ""} to ${ev.to_agent} (${lastError}). Event ${ev.id} is marked failed.`);
    return { ok: false, state: "failed", error: `not delivered to ${ev.to_agent}: ${lastError}` };
  }
  // Events left accepted or delivered (for example by a gateway restart) are picked up again; past their limit they fail with a notice.
  async function sweep() {
    const out = { redelivered: 0, failed: 0 };
    for (const ev of store.unfinished()) {
      if (!(ev.deadline && ev.deadline < now())) continue; // still inside its limit: someone is working on it
      if (!store.claim(ev.id, ev.deadline, now() + limits.wakeMs)) continue; // another process took it
      if (ev.to_agent && ev.type === "question.asked" && (ev.attempts ?? 0) < limits.retries + 1) { await deliver(store.get(ev.id)); out.redelivered += 1; }
      else { await fail(ev, "time limit passed", `Event ${ev.id} (${ev.type}) was not finished in time and is marked failed.`); out.failed += 1; }
    }
    return out;
  }
  return { deliver, sweep };
}
