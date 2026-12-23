import random
from collections import Counter
r = random.Random(0)
# region votes
def ask(p_right, trap):                                          # one attempt: right, or one of several wrong answers
    if r.random() < p_right: return "right"
    return "popular mistake" if r.random() < trap else f"wrong {r.randrange(6)}"
def vote(n, p, trap): return Counter(ask(p, trap) for _ in range(n)).most_common(1)[0][0] == "right"
def check(n, p, trap): return any(ask(p, trap) == "right" for _ in range(n))       # a test that recognises a right answer
rate = lambda f, *a: sum(f(*a) for _ in range(20000)) / 20000

print("attempts        1      3      5     15")
for name, f, p, trap in (("vote, mistakes differ", vote, .45, 0), ("vote, same mistake", vote, .45, 1), ("a real check", check, .45, 1)):
    print(f"{name:<23}" + "".join(f"{rate(f, n, p, trap):>6.0%} " for n in (1, 3, 5, 15)))
# endregion
