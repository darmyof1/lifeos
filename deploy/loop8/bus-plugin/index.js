// Event bus plugin entry (scratch only, APR-0158). Registers three tools; the caller's agent id comes from the host, never from the model.
import { definePluginEntry } from "openclaw/plugin-sdk/plugin-entry";
import { openStore } from "./src/store.js";
import { createBus } from "./src/bus.js";
import { createInboundHandler } from "./src/inbound.js";
import fs from "node:fs";
import { execFile } from "node:child_process";

const obj = (properties, required = []) => ({ type: "object", properties, required, additionalProperties: false });
const S = (description) => ({ type: "string", description });
const result = (d) => ({ content: [{ type: "text", text: JSON.stringify(d) }], details: d });

export default definePluginEntry({
  id: "event-bus", name: "General event bus", description: "Scratch-only event bus",
  register(api) {
    const cfg = api.pluginConfig ?? {}; // plugin config (dbPath, workspaces, types, notifyFile, wakeMs) wins over the environment, so no service file needs an edit
    const dbPath = cfg.dbPath || process.env.BUS_DB, root = cfg.workspaces || process.env.BUS_WORKSPACES;
    const allowedTypes = Array.isArray(cfg.types) && cfg.types.length ? cfg.types : (process.env.BUS_TYPES ? process.env.BUS_TYPES.split(",") : null);
    if (!dbPath || !root) { api.logger?.warn?.("event-bus: BUS_DB and BUS_WORKSPACES are not set; tools not registered"); return; }
    const store = openStore(dbPath);
    let n = 0;
    const wake = async ({ agent, sessionKey, message, timeoutMs }) => {
      n += 1;
      try {
        const { runId } = await api.runtime.subagent.run({ sessionKey, message, idempotencyKey: `${sessionKey}:${n}` });
        const w = await api.runtime.subagent.waitForRun({ runId, timeoutMs });
        if (w?.status && w.status !== "ok") return { ok: false, error: `run ${w.status}` };
        const m = await api.runtime.subagent.getSessionMessages({ sessionKey, limit: 30 });
        const last = [...(m.messages ?? [])].reverse().find((x) => x.role === "assistant" && (Array.isArray(x.content) ? x.content.some((c) => c.text) : x.content));
        const text = Array.isArray(last?.content) ? last.content.map((c) => c.text ?? "").join("") : String(last?.content ?? "");
        return { ok: true, text };
      } catch (e) { return { ok: false, error: String(e.message).slice(0, 120) }; }
    };
    // The CEO notice: in scratch a recorder writes one line per notice to BUS_NOTIFY_RECORD (no Slack message). A live sender is a later, separate step.
    const notify = async (n) => { const rec = cfg.notifyFile || process.env.BUS_NOTIFY_RECORD; if (rec) fs.appendFileSync(rec, JSON.stringify({ time: new Date().toISOString(), event_id: n.event_id, text: n.text }) + "\n"); return { ok: true }; };
    // The phone alert: a command from the plugin config (alertCommand, for example ~/bin/notify-ceo.sh) is run with a title and ONE generic text.
    // Nothing from the event goes into it. It never waits for the phone and never throws.
    const alert = cfg.alertCommand ? async (text) => { try { execFile(String(cfg.alertCommand), ["LifeOS", text], { timeout: 15000 }, () => {}).unref?.(); } catch { /* a failed alert never blocks */ } } : null;
    const bus = createBus({ store, notify, alert, root, wake, limits: { retries: 2, wakeMs: Number(cfg.wakeMs || process.env.BUS_WAKE_MS) || 120000 }, allowedTypes });
    bus.recover().then((r) => api.logger?.info?.(`event-bus: start check done (${JSON.stringify(r)})`)).catch((e) => api.logger?.warn?.(`event-bus: start check failed: ${e.message}`));
    api.on("message_received", createInboundHandler(store));
    const timer = setInterval(() => { bus.recover().then(() => bus.verify()).catch(() => {}); }, 15000); timer.unref?.();
    const as = (ctx) => ctx.agentId ?? null;
    api.registerTool((ctx) => ({
      name: "bus_publish",
      description: "Send ONE event to the bus. Code checks it, stores it once, writes the lines or wakes the agent, and says whether it landed. Never say something is recorded unless this returns ok true and state done.",
      parameters: obj({
        type: S("record.logged, purchase.recorded, budget.set, calendar.requested or question.asked"),
        request_id: S("one id per CEO message; every event from that message uses the same one"),
        item: S("the thing: a name such as test-cushion9"), status: S("planned or paid (purchases)"), amount: { type: "number" }, currency: S("DOP unless said"),
        owner: S("clo or cho for purchases; cho, clo or cfo for records"), note: S("short text"), reason: S("budget reason"), to: S("target agent for a question"), question: S("the question"),
        title: S("calendar title"), start: S("YYYY-MM-DD HH:MM"), end: S("YYYY-MM-DD HH:MM, optional for an appointment (code uses one hour and says so)"), moves: S("event ID of the calendar entry this one replaces"),
        block: S("busy only when the CEO's own words say so"), all_day: { type: "boolean", description: "true for whole days: start and end are days YYYY-MM-DD" }, topic: S("the owner's topic from its topics list: for record.logged, and for a purchase that fits a topic file (for example an online purchase)"), ceo_words: S("the CEO's exact words when block is busy"), private: { type: "boolean" }, new: { type: "boolean", description: "true only for a second real purchase of the same item" },
      }, ["type"]),
      async execute(_id, params) { return result(await bus.publish(as(ctx), params, { sessionKey: ctx.sessionKey })); },
    }), { name: "bus_publish" });
    api.registerTool((ctx) => ({
      name: "bus_read",
      description: "Read the bus. view events (default), spent (sum of paid purchases for one item, planned not counted) or calendar (current entries only). Test items (test- names) are left out unless you name one or set include_tests.",
      parameters: obj({ view: S("events, spent (one total per currency), calendar, search, told (what the CEO last told an agent) or topics (agent = the owner)"), q: S("words to look for (view search: old records from before the bus)"), agent: S("only events from or to this agent"), item: S("an item name"), status: S("planned or paid"), type: S("event type"), since_hours: { type: "number" }, include_tests: { type: "boolean" }, from: S("calendar from YYYY-MM-DD"), to: S("calendar to YYYY-MM-DD"), title: S("calendar entry name"), limit: { type: "number" } }),
      async execute(_id, params) { return result(bus.read(as(ctx), params)); },
    }), { name: "bus_read" });
    api.registerTool((ctx) => ({
      name: "bus_finish",
      description: "Close an event that was sent to you, with a short result. Only the agent the event is for can close it.",
      parameters: obj({ event_id: S("the event ID"), result: S("short result in plain words") }, ["event_id", "result"]),
      async execute(_id, params) { return result(bus.finish(as(ctx), params)); },
    }), { name: "bus_finish" });
  },
});
