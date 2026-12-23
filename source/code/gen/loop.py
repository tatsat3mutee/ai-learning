import random
from collections import Counter, defaultdict
TEXT = """the cat sat on the mat . the dog sat on the rug . the cat saw the dog . the dog saw the bird . the bird sat on the tree .
a small cat sat on a small mat . the bird saw a small dog . the dog ran to the tree . the cat ran to the mat ."""
# region model
follows = defaultdict(Counter)                                   # the whole "model": which word came after which, and how often
tokens = TEXT.split()
for a, b in zip(tokens, tokens[1:]): follows[a][b] += 1
# endregion
# region loop
def generate(first, temperature, r, limit=12):
    out = [first]
    while len(out) < limit and out[-1] != ".":                   # stop at the end sign or at the limit
        options = follows[out[-1]]                               # 1. scores for every possible next word
        if temperature == 0: nxt = max(options, key=options.get) # 2. choose one
        else: nxt = r.choices(list(options), [n ** (1 / temperature) for n in options.values()])[0]
        out.append(nxt)                                          # 3. add it, and go round again
    return " ".join(out)
# endregion
# region show
for t in (0, 0.5, 1.5):
    r = random.Random(5); print(f"temperature {t}")
    for _ in range(3): print("   ", generate("the", t, r))
# endregion
