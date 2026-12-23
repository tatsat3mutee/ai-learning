"""Train a tokenizer on 150,000 characters of Python's own documentation, then compare ways to write the same facts."""
import json, pydoc_data.topics as docs, re
from collections import Counter, defaultdict
TEXT = " ".join(docs.topics[k] for k in sorted(docs.topics))[:150_000]

# region fast
def train(text, merges):
    """The same idea as bpe.py, but each different word is counted once, so it is fast enough for real text."""
    words = {tuple(w.encode()[i:i + 1] for i in range(len(w.encode()))): n for w, n in Counter(re.findall(r" ?[^\s]+|\s+", text)).items()}
    rules = []
    for _ in range(merges):
        pairs = Counter()
        for w, n in words.items():
            for p in zip(w, w[1:]): pairs[p] += n
        best = max(pairs, key=lambda p: (pairs[p], p)); rules.append(best)
        words = {glue(w, best): n for w, n in words.items()}
    return {p: i for i, p in enumerate(rules)}
# endregion
def glue(w, pair):
    if pair[0] not in w: return w
    out, i = [], 0
    while i < len(w):
        if w[i:i + 2] == pair: out.append(w[i] + w[i + 1]); i += 2
        else: out.append(w[i]); i += 1
    return tuple(out)
def pieces(text, rules):
    out = []
    for word in re.findall(r" ?[^\s]+|\s+", text):
        b = word.encode(); w = tuple(b[i:i + 1] for i in range(len(b)))
        while len(w) > 1:
            p = min(zip(w, w[1:]), key=lambda p: rules.get(p, 1e9))
            if p not in rules: break
            w = glue(w, p)
        out += w
    return out

# region compare
rows = [{"order_id": 1000 + i, "status": ["paid", "sent", "late"][i % 3], "amount": 450 + 37 * i} for i in range(20)]
table = "order_id,status,amount\n" + "\n".join(f"{r['order_id']},{r['status']},{r['amount']}" for r in rows)
ways = {"JSON, indented": json.dumps(rows, indent=2), "JSON, compact": json.dumps(rows, separators=(",", ":")), "table (CSV)": table}
# endregion
if __name__ == "__main__":
    rules = train(TEXT, 1500)
    print("20 orders, written three ways")
    for name, text in ways.items(): print(f"  {name:<16}{len(text):>6} characters{len(pieces(text, rules)):>6} tokens")
    print("\nhow some things are cut")
    for s in (" the function returns", " unbelievable", " 8f14e45f-ceea", " 1234567", " मूल्य"):
        p = pieces(s, rules); print(f"  {s.strip():<22}{len(p):>3} tokens   " + "|".join(x.decode(errors="replace").replace("\ufffd", "·") for x in p))
