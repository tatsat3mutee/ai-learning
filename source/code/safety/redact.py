import re
# region redact
KINDS = {"EMAIL": r"[\w.+-]+@[\w-]+\.[\w.]+", "CARD": r"\b(?:\d[ -]?){15}\d\b", "PHONE": r"\+91[ -]?\d{5}[ -]?\d{5}\b", "KEY": r"\bsk-[A-Za-z0-9]{8,}\b"}
def hide(text):
    found = {}
    for kind, pattern in KINDS.items():
        def swap(m):
            for tag, value in found.items():
                if value == m[0]: return tag
            tag = f"<{kind}_{1 + sum(t.startswith('<' + kind) for t in found)}>"; found[tag] = m[0]; return tag
        text = re.sub(pattern, swap, text)
    return text, found
def show(text, found):
    for tag, value in found.items(): text = text.replace(tag, value)
    return text

msg = "Hi, Asha Rao here (asha@example.com, +91 98765 43210). Card 4111 1111 1111 1111 was charged twice. I'm at 14 Lake Road, and I'm diabetic, so I need the order today."
safe, found = hide(msg)
print("the model sees:", safe)
print("\nthe model says: I've written to <EMAIL_1>.")
print("customer sees: ", show("I've written to <EMAIL_1>.", found))
# endregion
