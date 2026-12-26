// Throwaway spike (handover 54, step 0). Scratch only.
import { definePluginEntry } from "openclaw/plugin-sdk/plugin-entry";
import { DatabaseSync } from "node:sqlite";
const obj = (properties, required = []) => ({ type: "object", properties, required, additionalProperties: true });
const out = (d) => ({ content: [{ type: "text", text: JSON.stringify(d) }], details: d });
let n = 0;
export default definePluginEntry({
  id: "bus-spike", name: "Bus spike", description: "spike",
  register(api) {
    const dbPath = process.env.SPIKE_DB;
    const db = new DatabaseSync(dbPath);
    db.exec("create table if not exists ev (id integer primary key, key text unique, agent text, status text)");
    api.registerTool((ctx) => ({
      name: "spike_who", description: "Report which agent and session the host says is calling. Takes any 'from' field and ignores it.",
      parameters: obj({ from: { type: "string" } }),
      async execute(_id, params) { return out({ hostAgentId: ctx.agentId ?? null, hostSessionKey: ctx.sessionKey ?? null, modelClaimedFrom: params.from ?? null }); },
    }), { name: "spike_who" });
    api.registerTool((ctx) => ({
      name: "spike_store", description: "Insert an event with a unique key inside a transaction, or list counts.",
      parameters: obj({ key: { type: "string" }, op: { type: "string" } }),
      async execute(_id, params) {
        if (params.op === "list") return out({ rows: db.prepare("select count(*) c from ev").get().c, unfinished: db.prepare("select count(*) c from ev where status != 'done'").get().c, node: process.version });
        let res;
        db.exec("begin immediate");
        try {
          const r = db.prepare("insert or ignore into ev (key, agent, status) values (?,?,?)").run(params.key, ctx.agentId ?? "?", "accepted");
          res = { inserted: Number(r.changes) === 1 };
          if (params.op === "fail") throw new Error("forced rollback");
          db.exec("commit");
        } catch (e) { db.exec("rollback"); res = { rolledBack: true, error: String(e.message) }; }
        return out(res);
      },
    }), { name: "spike_store" });
    api.registerTool((ctx) => ({
      name: "spike_wake", description: "Wake a named agent in its own new session and return its final answer.",
      parameters: obj({ agent: { type: "string" }, text: { type: "string" } }, ["agent", "text"]),
      async execute(_id, params) {
        n += 1; const sessionKey = `agent:${params.agent}:bus-spike-${Date.now()}-${n}`;
        try {
          const { runId } = await api.runtime.subagent.run({ sessionKey, message: params.text, idempotencyKey: sessionKey });
          const w = await api.runtime.subagent.waitForRun({ runId, timeoutMs: 120000 });
          const m = await api.runtime.subagent.getSessionMessages({ sessionKey, limit: 20 });
          const last = [...(m.messages ?? [])].reverse().find((x) => x.role === "assistant");
          const txt = Array.isArray(last?.content) ? last.content.map((c) => c.text ?? "").join("") : String(last?.content ?? "");
          return out({ ok: true, waitStatus: w?.status ?? null, answer: txt.slice(0, 300), sessionKey: sessionKey.replace(/\d{6,}/, "<n>") });
        } catch (e) { return out({ ok: false, error: String(e.message).slice(0, 300) }); }
      },
    }), { name: "spike_wake" });
  },
});
