import re
doc = """# Returns
You may return an item within 30 days of delivery. It must be unused.
# Final Sale
Items marked Final Sale cannot be returned. This does not apply if they arrive faulty.
# Refunds
Refunds go to the original card within 5 to 7 working days."""

# region size
def by_size(text, n=95): return [text[i:i + n] for i in range(0, len(text), n)]
# endregion
# region heading
def by_heading(text):
    parts = re.findall(r"# (.+)\n((?:(?!# ).*\n?)+)", text)
    return [f"[{title}] {body.strip()}" for title, body in parts]                    # keep the title with the text
# endregion
if __name__ == "__main__":
    for name, cut in (("every 95 characters", by_size), ("by heading", by_heading)):
        print(name)
        for c in cut(doc): print("  |", c.replace("\n", " / "))
        print()
