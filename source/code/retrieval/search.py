import json, math, pathlib, re
from collections import Counter
from pages import PAGES, QUESTIONS
IDS = list(PAGES)
VEC = json.loads((pathlib.Path(__file__).parent / "vectors.json").read_text())      # real word vectors, 300 numbers each
def words(text): return re.findall(r"[a-z]+-?\d+|[a-z']+|\d+", text.lower())
COMMON = set("a an the is it i my me you your we our do does to of in on at for or and be can will what how when with any all that this was are if by not does did has have there into about something here".split())
def stem(w): return w[:-3] + 'y' if w.endswith('ies') else w[:-1] if w.endswith('s') and len(w) > 3 else w      # batteries -> battery
def terms(text): return [stem(w) for w in words(text) if w not in COMMON]
def cos(a, b): return sum(x * y for x, y in zip(a, b))                              # vectors are already length 1

# region bm25
DOCS = {i: Counter(terms(PAGES[i])) for i in IDS}
AVG = sum(sum(d.values()) for d in DOCS.values()) / len(DOCS)
def rarity(w, docs=DOCS):
    n = sum(w in d for d in docs.values())
    return math.log(1 + (len(DOCS) - n + .5) / (n + .5))                            # in one page: high. In all: near zero

def by_word(question, docs=DOCS):
    score = {}
    for i, d in docs.items():
        long = .25 + .75 * sum(d.values()) / AVG                                    # a long page matches by luck more often
        score[i] = sum(rarity(w, docs) * d[w] * 2.2 / (d[w] + 1.2 * long) for w in set(terms(question)))
    return sorted(IDS, key=lambda i: -score[i])
# endregion

# region meaning
def embed(text):                                                                    # average the word vectors, rare words count more
    vs = [[rarity(stem(w)) * x for x in VEC[w]] for w in words(text) if w in VEC and w not in COMMON]
    v = [sum(c) for c in zip(*vs)] or [0] * 300
    size = math.sqrt(sum(x * x for x in v)) or 1
    return [x / size for x in v]
PAGE_VEC = {i: embed(PAGES[i]) for i in IDS}
def by_meaning(question):
    q = embed(question)
    return sorted(IDS, key=lambda i: -cos(q, PAGE_VEC[i]))
# endregion

# region fuse
def both(question, k=60):
    score = Counter()
    for ranking in (by_word(question), by_meaning(question)):
        for place, i in enumerate(ranking, 1): score[i] += 1 / (k + place)          # only the place counts, not the score
    return [i for i, _ in score.most_common()]
# endregion

HINTS = {     # one line per page, in customers' words
"returns/window": "send back, give back, how long, too late", "returns/how": "send back, pickup, label", "returns/sale": "discount, clearance, bargain, give back",
"refunds/time": "money back, when", "refunds/voucher": "gift card", "shipping/time": "how fast, how long, arrive", "shipping/cost": "shipping fee, free shipping",
"shipping/abroad": "foreign country, international, overseas, deliver to another country", "payment/E-4417": "card rejected", "payment/E-4471": "timed out",
"payment/methods": "pay later, pay on arrival, how can I pay", "account/password": "cannot log in, locked out", "account/delete": "remove personal information, privacy",
"account/email": "new address", "warranty/length": "broke, broken, earphones, repair", "warranty/battery": "drains quickly, dies fast",
"product/WX-200": "hours, last, charger", "product/WX-300": "hours, last, charger"}
# region hints
RICH = {i: Counter(terms(PAGES[i] + " " + HINTS[i])) for i in IDS}
def with_hints(question): return by_word(question, RICH)
# endregion

# region evaluate
def recall(find, k): return sum(answer in find(q)[:k] for q, answer in QUESTIONS)
if __name__ == "__main__":
    print(f"{'':<22}first   in top 3   in top 5   (of {len(QUESTIONS)})")
    for name, find in (("same words (BM25)", by_word), ("same meaning", by_meaning), ("both, merged", both), ("words, with hints", with_hints)):
        print(f"{name:<22}{recall(find, 1):>5}{recall(find, 3):>11}{recall(find, 5):>11}")
# endregion
