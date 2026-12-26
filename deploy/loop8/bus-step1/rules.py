#!/usr/bin/env python3
"""The purchase rules of bus step 1 (APR-0158, handover 55): which rule lines leave and which one line each agent gets. Used by install and rollback."""
MARK = "instruction set bus-1"
LEAVES = {  # the line that starts with this text leaves the agent's AGENTS.md
    "coo": "- Purchases (P-57, instruction set v1.10.14):",
    "cho": "- Purchases (P-57, instruction set v1.13):",
    "cfo": "- Purchases (P-57, instruction set v1.19):",
    "clo": "- Purchases (P-57, instruction set v1.5):",
}
BODY = ("when the CEO's own message to you holds a purchase with an amount (planned, paid, corrected or refunded), call bus_publish with type purchase.recorded, "
        "item, status, amount, currency (DOP when none is given) and owner (clo or cho; ask the CEO once 'CHO or CLO?' when it is not clear). Do not send a PURCHASE message and do not write the purchase line yourself: "
        "code writes the owner line and the CFO line together. Say it is recorded only when the result has ok true and state done. If the result has tell_ceo, say that sentence to the CEO. "
        "If it has ok false, say it was not recorded and why; do not retry with other values unless the error says what to correct. A plan to buy is status planned; a payment is paid; a fixed amount is corrected; money back is refunded.")
ADDS = {
    "coo": "- Purchases on the bus (" + MARK + "): " + BODY + " Whose file: shows, trips, hobbies, pets, home, vehicles and e-commerce are owner clo; sleep, workouts, food and supplements are owner cho.",
    "cho": "- Purchases on the bus (" + MARK + "): " + BODY,
    "clo": "- Purchases on the bus (" + MARK + "): " + BODY,
    "cfo": "- Purchases on the bus (" + MARK + "): purchases now arrive as bus events and code writes the CFO line; you no longer receive PURCHASE messages and you never write a purchase line yourself. " + BODY.replace("when the CEO's own message to you holds", "if the CEO tells you directly about"),
}
AGENTS = ["coo", "cho", "cfo", "clo"]
TOOLS = ["bus_publish", "bus_read", "bus_finish"]
