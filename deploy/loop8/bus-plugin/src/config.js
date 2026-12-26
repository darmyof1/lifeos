// Shared constants: agents, types, who may request what (design section 6), owners and their files.
export const AGENTS = ["coo", "cos", "cho", "cfo", "clo"];
export const CHIEFS = ["cho", "cfo", "clo"];
export const TYPES = ["record.logged", "purchase.recorded", "budget.set", "calendar.requested", "question.asked"];
export const ITEM_STATUS = ["planned", "paid", "corrected", "refunded"];
// Owner file per owner agent (state folder of that agent).
export const OWNER_FILE = { cho: "health-plan.md", clo: "lifestyle.md", cfo: "budget.md" };
// Plain records (record.logged) go to the owner's record file; for the CFO that is the investments file.
export const RECORD_FILE = { cho: "health-plan.md", clo: "lifestyle.md", cfo: "investments.md" };
export const LIMITS = { retries: 2, wakeMs: 120000 };

// Who may request a record (design section 6). Returns null when allowed, else a short message.
export function mayRequest(from, type, owner) {
  if (!AGENTS.includes(from)) return "unknown sender";
  if (type === "calendar.requested" || type === "question.asked") return null;
  if (type === "purchase.recorded") return from === "coo" || CHIEFS.includes(from) ? null : "only the COO or a chief may record a purchase";
  if (type === "budget.set") return from === "cfo" || from === "coo" ? null : "only the CFO, or the COO for the CEO, may set a budget";
  if (type === "record.logged") {
    if (!owner) return "name the owner (cho, clo or cfo)";
    return from === owner || from === "coo" ? null : `only ${owner}, or the COO for the CEO, may log a ${owner} record`;
  }
  return "unknown type";
}
