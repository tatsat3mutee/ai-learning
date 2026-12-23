import json, math, pathlib, re
VEC = json.loads((pathlib.Path(__file__).parent / "vectors.json").read_text())       # real word vectors
SKIP = set("a an the is it i my me you your to of in on at for and be can will what how when with do does did not no this that was are has have been we".split())
# region sort
FOLDERS = {
 "money":    ["I was charged twice", "refund my payment", "wrong amount on the invoice"],
 "delivery": ["my parcel is late", "the courier never arrived", "package sent to the wrong address"],
 "account":  ["I forgot my password", "cannot log in", "change my email"]}

def meaning(text):
    vs = [VEC[w] for w in re.findall(r"[a-z]+", text.lower()) if w in VEC and w not in SKIP]
    v = [sum(c) for c in zip(*vs)]; size = math.sqrt(sum(x * x for x in v)); return [x / size for x in v]
def alike(a, b): return sum(x * y for x, y in zip(a, b))
known = [(folder, meaning(t)) for folder, ts in FOLDERS.items() for t in ts]

def sort(text):
    m = meaning(text); scores = {f: max(alike(m, k) for g, k in known if g == f) for f in FOLDERS}
    order = sorted(scores, key=scores.get, reverse=True)
    return order[0], scores[order[0]], scores[order[0]] - scores[order[1]]
# endregion
TESTS = [("the bill is too high", "money"), ("where is my shipment", "delivery"), ("I want my money returned", "money"), ("the driver left the box outside", "delivery"),
         ("my login does not work", "account"), ("please update my phone number", "account"), ("you took the cost from my card again", "money"), ("reset the password", "account"),
         ("I have a payment problem with a late parcel", "?"), ("do you sell shoes", "?")]
if __name__ == "__main__":
    print(f"{'':<46}folder     alike   lead")
    for t, want in TESTS:
        f, s, lead = sort(t); print(f"{t:<46}{f:<11}{s:.2f}{lead:>7.2f}   {'ok' if f == want else 'should not be sorted' if want == '?' else 'WRONG, ' + want}")
