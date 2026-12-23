docs = {"returns": "Items may be returned within 30 days of delivery",
        "shipping": "How long delivery takes: orders arrive in three to five days",
        "error codes": "Code E-4417 means the card was declined by the bank"}
SAME = {"send": "return", "back": "return", "returned": "return", "purchase": "item", "items": "item"}   # a toy stand-in for meaning

def words(text): return {w.strip("?:,.").lower() for w in text.split()} - {"how", "do", "i", "to", "a", "the", "is", "of", "in", "what", "my", "have"}
def by_word(q, d): return len(words(q) & words(d))
def by_meaning(q, d): return len({SAME.get(w, w) for w in words(q)} & {SAME.get(w, w) for w in words(d)} - {"e-4417"})

for q in ("How long do I have to send a purchase back?", "What is E-4417?"):
    print(q)
    for name, score in (("same words", by_word), ("same meaning", by_meaning)):
        s = {k: score(q, d) for k, d in docs.items()}; best = max(s, key=s.get)
        print(f"   {name:<13} finds: {best if s[best] else 'nothing'}")
