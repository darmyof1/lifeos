#!/usr/bin/env python3
"""The purchase rules of bus step 1 (APR-0158, handover 55; changed in handover 56): which rule lines leave, which one line each agent gets,
and which sentences leave the COO's Send call rule. Used by install and rollback (step1.py)."""
import re

MARK = "instruction set bus-1"
LEAVES = {  # the line that starts with this text leaves the agent's AGENTS.md
    "coo": "- Purchases (P-57, instruction set v1.10.14):",
    "cho": "- Purchases (P-57, instruction set v1.13):",
    "cfo": "- Purchases (P-57, instruction set v1.19):",
    "clo": "- Purchases (P-57, instruction set v1.5):",
}
# The COO's Send call rule (P-62) also speaks of PURCHASE messages. Only these two sentences leave it; every other word stays.
SEND_CALL = "- Send call (P-62,"
SEND_CALL_SENTENCES = [
    re.compile(r" ?Send the CFO each purchase once per item and status: .*?already has it\."),
    re.compile(r" ?When you route a purchase that the CEO told you to a chief to record, end your message with: The CFO has been told; do not send PURCHASE\."),
]
BODY = ("when the CEO's own message to you holds a purchase with an amount (planned, paid, corrected or refunded), call bus_publish with type purchase.recorded, "
        "item, status, amount, currency (DOP when none is given; USD stays USD) and owner (clo or cho; ask the CEO once 'CHO or CLO?' when it is not clear; a chief told directly is the owner). "
        "Two purchases in one message are two calls. Give the item its plain name, the same every time (put words like second or another in note, never in the item). If the purchase is an online order or fits another topic file of the owner, call bus_read with view topics and agent set to the owner, and give the topic that fits (purchase_topics) (the bus refuses a topic whose columns do not fit). "
        "Do not send a PURCHASE message and do not write the purchase line yourself: code writes the owner line and the CFO line together. "
        "Say it is recorded only when the result has ok true and state done. If the result has tell_ceo, say that sentence to the CEO. "
        "If it has ok false, say it was not recorded and why; do not retry with other values unless the error says what to correct. A plan to buy is status planned; a payment is paid; a fixed amount is corrected; money back is refunded. "
        "For how much was spent on an item, call bus_read with view spent: it gives one total per currency; say each currency on its own and never add them. "
        "Lines that carry a bus event ID (bus-...) are written by code: change a state file only by adding lines at its end, never rewrite a file from an older copy, and never edit, move or delete a line you did not write in this turn.")
ADDS = {
    "coo": "- Purchases on the bus (" + MARK + "): " + BODY + " Whose file: shows, trips, hobbies, games, pets, home, vehicles and e-commerce are owner clo; sleep, workouts, food and supplements are owner cho. An item that could belong to both (for example furniture or bedding that is for the home and for sleep) is not clear: ask 'CHO or CLO?' and record nothing until the CEO answers.",
    "cho": "- Purchases on the bus (" + MARK + "): " + BODY,
    "clo": "- Purchases on the bus (" + MARK + "): " + BODY,
    "cfo": "- Purchases on the bus (" + MARK + "): purchases now arrive as bus events and code writes the CFO line; you no longer receive PURCHASE messages and you never write a purchase line yourself. " + BODY.replace("when the CEO's own message to you holds", "when the CEO tells you directly about", 1),
}
AGENTS = ["coo", "cho", "cfo", "clo"]
ALL_FIVE = ["coo", "cho", "cfo", "clo", "cos"]
TOOLS = ["bus_publish", "bus_read", "bus_finish"]
