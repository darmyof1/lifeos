// peek56.mjs <agent sqlite> ... : counts, per file, the sessions_send calls whose message starts with PURCHASE (the old purchase message) and all sessions_send calls.
// Scratch only: reads the agent transcript tables of the scratch copy. Prints counts only.
import { DatabaseSync } from "node:sqlite"; import zlib from "node:zlib";
let purchase = 0, sends = 0;
for (const f of process.argv.slice(2)) {
  let db; try { db = new DatabaseSync(f, { readOnly: true }); } catch { continue; }
  for (const r of db.prepare("select event_json, event_zstd from transcript_events").all()) {
    let t = r.event_json; if (!t && r.event_zstd) { try { t = zlib.zstdDecompressSync(Buffer.from(r.event_zstd)).toString("utf8"); } catch { t = ""; } }
    if (!t || !t.includes("sessions_send")) continue;
    for (const m of t.matchAll(/"message"\s*:\s*"((?:[^"\\]|\\.)*)"/g)) { if (!t.includes('"sessions_send"')) continue; sends += 1; if (/^\s*PURCHASE\b/.test(m[1])) purchase += 1; }
  }
  db.close();
}
console.log(JSON.stringify({ sends, purchase }));
