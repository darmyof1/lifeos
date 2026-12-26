// Event bus plugin entry (scratch only, APR-0158). Registers three tools; the caller's agent id comes from the host, never from the model.
import { definePluginEntry } from "openclaw/plugin-sdk/plugin-entry";
import { openStore } from "./src/store.js";
import { createBus } from "./src/bus.js";

const obj = (properties, required = []) => ({ type: "object", properties, required, additionalProperties: false });
const S = (description) => ({ type: "string", description });
const result = (d) => ({ content: [{ type: "text", text: JSON.stringify(d) }], details: d });

export default definePluginEntry({
  id: "event-bus", name: "General event bus", description: "Scratch-only event bus",
  register(api) {
    const dbPath = process.env.BUS_DB, root = process.env.BUS_WORKSPACES;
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
    const bus = createBus({ store, root, wake, limits: { retries: 2, wakeMs: Number(process.env.BUS_WAKE_MS) || 120000 } });
    bus.recover().then((r) => api.logger?.info?.(`event-bus: start check done (${JSON.stringify(r)})`)).catch((e) => api.logger?.warn?.(`event-bus: start check failed: ${e.message}`));
    const timer = setInterval(() => { bus.recover().catch(() => {}); }, 15000); timer.unref?.();
    const as = (ctx) => ctx.agentId ?? null;
    api.registerTool((ctx) => ({
      name: "bus_publish",
      description: "Send ONE event to the bus. Code checks it, stores it once, writes the lines or wakes the agent, and says whether it landed. Never say something is recorded unless this returns ok true and state done.",
      parameters: obj({
        type: S("record.logged, purchase.recorded, budget.set, calendar.requested or question.asked"),
        request_id: S("one id per CEO message; every event from that message uses the same one"),
        item: S("the thing: a name such as test-cushion9"), status: S("planned or paid (purchases)"), amount: { type: "number" }, currency: S("DOP unless said"),
        owner: S("clo or cho for purchases; cho, clo or cfo for records"), note: S("short text"), reason: S("budget reason"), to: S("target agent for a question"), question: S("the question"),
        title: S("calendar title"), start: S("YYYY-MM-DD HH:MM"), end: S("YYYY-MM-DD HH:MM"), moves: S("event ID of the calendar entry this one replaces"),
        block: S("busy only when the CEO's own words say so"), ceo_words: S("the CEO's exact words when block is busy"), private: { type: "boolean" }, new: { type: "boolean", description: "true only for a second real purchase of the same item" },
      }, ["type"]),
      async execute(_id, params) { return result(await bus.publish(as(ctx), params)); },
    }), { name: "bus_publish" });
    api.registerTool((ctx) => ({
      name: "bus_read",
      description: "Read the bus. view events (default), spent (sum of paid purchases for one item, planned not counted) or calendar (current entries only). Test items (test- names) are left out unless you name one or set include_tests.",
      parameters: obj({ view: S("events, spent or calendar"), agent: S("only events from or to this agent"), item: S("an item name"), status: S("planned or paid"), type: S("event type"), since_hours: { type: "number" }, include_tests: { type: "boolean" }, from: S("calendar from YYYY-MM-DD"), to: S("calendar to YYYY-MM-DD"), title: S("calendar entry name"), limit: { type: "number" } }),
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
