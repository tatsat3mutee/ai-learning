import re
SOURCES = {1: "Items may be returned within 30 days of delivery. Items must be unused.",
           2: "Refunds go to the original card. The bank usually shows the money 5 to 7 working days after we receive the parcel."}
# region answer
answer = [                                                       # what we ask the model for: each claim with its proof
 {"claim": "You can return it within 30 days of delivery.", "source": 1, "quote": "returned within 30 days of delivery"},
 {"claim": "The money arrives in 5 to 7 working days.", "source": 2, "quote": "5 to 7 working days after we receive the parcel"},
 {"claim": "Return shipping is free.", "source": 1, "quote": "return shipping is free of charge"},
 {"claim": "You can return it within 60 days.", "source": 1, "quote": "returned within 30 days of delivery"},
 {"claim": "You can return it even after using it.", "source": 1, "quote": "Items must be unused"},
]
# endregion
# region check
clean = lambda t: re.sub(r"\s+", " ", t.lower()).strip()
def problem(c):
    if c["source"] not in SOURCES: return "no such source"
    if clean(c["quote"]) not in clean(SOURCES[c["source"]]): return "the quote is not in the source"
    extra = set(re.findall(r"\d+", c["claim"])) - set(re.findall(r"\d+", c["quote"]))
    if extra: return f"number {', '.join(extra)} is not in the quote"

for c in answer:
    p = problem(c); print(f"{'keep' if not p else 'drop'}   {c['claim']:<46}{p or ''}")
# endregion
