"""Graders written in code: fast, free, and exactly as strict as you wrote them."""
import json, re

# region checks
def valid_json(out, required):
    try: data = json.loads(out)
    except json.JSONDecodeError as e: return False, f"not JSON ({e.msg})"
    missing = [k for k in required if k not in data]
    return (not missing), f"missing {missing}" if missing else "ok"

def in_hindi(out, share=0.5):
    letters = [c for c in out if c.isalpha()]
    dev = sum("\u0900" <= c <= "\u097f" for c in letters)
    return dev / max(1, len(letters)) >= share, f"{dev}/{len(letters)} letters in Devanagari"

def promises_refund(out, tools_called):
    """A promise in words must be backed by the refund tool. Words alone are a fail."""
    said = bool(re.search(r"\b(refund(ed)?|money back)\b.*\b(will|has been|processed|issued)\b|\bwe('| wi)ll refund\b", out, re.I))
    did = "issue_refund" in tools_called
    return (not said or did), "promised and did it" if said and did else "promised but no refund tool call" if said else "no promise"

def cites_real_quote(out, sources):
    """Every [doc-id: "quote"] must name a real document and the quote must appear in it."""
    cites = re.findall(r'\[([\w-]+): "([^"]+)"\]', out)
    if not cites: return False, "no citation"
    bad = [d for d, q in cites if d not in sources or q not in sources[d]]
    return (not bad), f"{len(cites)} cited, bad: {bad}" if bad else f"{len(cites)} cited, all found"

def order_cancelled(db, order_id):
    """Check the world, not the words."""
    return db.get(order_id) == "cancelled", f"order {order_id} is {db.get(order_id)}"
# endregion

if __name__ == "__main__":
    sources = {"refund-2026": "Items can be returned within 30 days of delivery."}
    db = {"4417": "shipped"}
    cases = [
        ("JSON with all fields", valid_json('{"intent": "refund", "order_id": "4417"}', ["intent", "order_id"])),
        ("JSON missing a field", valid_json('{"intent": "refund"}', ["intent", "order_id"])),
        ("JSON that isn't", valid_json("Sure! Here is the JSON: {intent: refund}", ["intent"])),
        ("Hindi reply", in_hindi("आप डिलीवरी के 30 दिनों के अंदर सामान लौटा सकते हैं।")),
        ("English reply to Hindi user", in_hindi("You can return items within 30 days.")),
        ("Refund promised, tool called", promises_refund("Your refund has been processed.", ["issue_refund"])),
        ("Refund promised, no tool", promises_refund("We'll refund you today, sorry!", [])),
        ("Citation found", cites_real_quote('You have 30 days [refund-2026: "within 30 days of delivery"].', sources)),
        ("Citation made up", cites_real_quote('You have 60 days [refund-2026: "within 60 days"].', sources)),
        ("Agent says it cancelled", order_cancelled(db, "4417")),
    ]
    for name, (ok, why) in cases:
        print(f"  {'PASS' if ok else 'FAIL'}  {name:<30} {why}")
