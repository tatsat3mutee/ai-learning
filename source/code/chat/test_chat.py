import sys, pathlib; sys.path.insert(0, str(pathlib.Path(__file__).parent))
import numpy as np, clean, budget, tiny
kept, dropped = clean.clean(clean.PAGES); d = dict(dropped)
assert [n for n, _ in kept] == ["recipe", "history", "forum", "contact"], kept
assert "exam" in d["exam answers"] and "recipe" in d["recipe blog"]
assert "@" not in dict(kept)["contact"] and "98450" not in dict(kept)["contact"]
assert clean.clean([("empty", "")]) == ([], [("empty", "too short, no sentences")])
N, D = budget.best(6 * 70e9 * 1.4e12); assert 60e9 < N < 85e9 and 15 < D / N < 25          # close to what Chinchilla used
x, y = tiny.chat_examples(["peru"]); assert [tiny.VOCAB[i] for i in y] == "the capital of peru is lima . <end>".split()
a = tiny.Tiny(); X, Y = tiny.examples(tiny.RAW[:64])                                        # the gradient against a small nudge
import copy
b = copy.deepcopy(a); b.t = 0; before = b.p["W"][5, 7]; eps = 1e-5
def loss(m): s = m.forward(X)[3]; s = s - s.max(1, keepdims=True); return float((np.log(np.exp(s).sum(1)) - s[np.arange(len(Y)), Y]).mean())
for k, at in (("W", (5, 7)), ("E", (3, 2)), ("P", (4, 1, 1)), ("U", (7, 3))):
    up, down = copy.deepcopy(a), copy.deepcopy(a); up.p[k][at] += eps; down.p[k][at] -= eps
    c = copy.deepcopy(a); c.step(X, Y, 0.0); g = c.m[k][at] / .1
    assert abs((loss(up) - loss(down)) / (2 * eps) - g) < 1e-6, k
print("chat: all tests passed")
