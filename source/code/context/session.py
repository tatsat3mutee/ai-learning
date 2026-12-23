"""A realistic 24-turn coding session as plain messages, so we can measure what fills the window."""
import random

def tokens(text):
    return max(1, len(text) // 4)                  # about four characters per token, as before

SYSTEM = "You are a careful coding agent. " + "Rules: read before editing, run tests after every edit, " * 12
TOOLS = "read_file(path, offset) search_code(pattern) replace_text(path, old, new) run_tests() " * 40

def session(turns=24, seed=3):
    r = random.Random(seed)
    files = ["billing/invoice.py", "billing/tax.py", "billing/discounts.py", "api/routes.py", "tests/test_invoice.py"]
    msgs = [{"role": "system", "kind": "system", "text": SYSTEM},
            {"role": "system", "kind": "tools", "text": TOOLS},
            {"role": "user", "kind": "task", "text": "Invoices with a 10% discount and GST show the wrong total. Fix it."}]
    for t in range(1, turns + 1):
        f = r.choice(files)
        action = ["read_file", "search_code", "run_tests", "read_file", "replace_text"][t % 5]
        msgs.append({"role": "assistant", "kind": "reasoning", "turn": t,
                     "text": f"Turn {t}: I will {action} on {f} to check how the discount is applied. " * 2})
        size = {"read_file": r.randint(1800, 9000), "search_code": r.randint(300, 1500),
                "run_tests": r.randint(600, 4000), "replace_text": 60}[action]
        body = (f"{action} {f}\n" + "    line of code or test output\n" * (size // 30))[:size]
        if action == "run_tests" and t > 18: body = "PASS\n" + body
        msgs.append({"role": "tool", "kind": "result", "turn": t, "tool": action, "file": f, "text": body})
    return msgs
