import numpy as np
rng = np.random.default_rng(3)
def make(n):                                                     # the truth: a curve. What we see: the curve plus noise
    x = rng.uniform(0, 10, (n, 5)); y = np.sin(x[:, 0]) * 3 + x[:, 1] * .4 + rng.normal(0, 1, n); return x, y
X, Y = make(300); Xt, Yt = make(1000)

# region tree
def fit(x, y, depth, few=None):
    if depth == 0 or len(y) < 4: return y.mean()
    best = None
    for f in (range(5) if few is None else rng.choice(5, few, replace=False)):
        for cut in np.quantile(x[:, f], np.linspace(.05, .95, 19)):
            low = x[:, f] < cut
            if low.sum() < 2 or (~low).sum() < 2: continue
            err = y[low].var() * low.sum() + y[~low].var() * (~low).sum()
            if best is None or err < best[0]: best = (err, f, cut, low)
    if best is None: return y.mean()
    _, f, cut, low = best
    return f, cut, fit(x[low], y[low], depth - 1, few), fit(x[~low], y[~low], depth - 1, few)

def ask(tree, row):
    while isinstance(tree, tuple): tree = tree[2] if row[tree[0]] < tree[1] else tree[3]
    return tree
predict = lambda tree, x: np.array([ask(tree, row) for row in x])
error = lambda guess, y: np.mean((guess - y) ** 2)
# endregion

# region compare
deep = fit(X, Y, 12)
print(f"one deep tree    seen {error(predict(deep, X), Y):5.2f}   new {error(predict(deep, Xt), Yt):5.2f}")

votes = []
for _ in range(60):                                              # forest: many deep trees, each on a random resample
    i = rng.integers(0, 300, 300); votes.append((fit(X[i], Y[i], 12, 3)))
print(f"forest of 60     seen {error(np.mean([predict(t, X) for t in votes], 0), Y):5.2f}   new {error(np.mean([predict(t, Xt) for t in votes], 0), Yt):5.2f}")

now, new = np.full(300, Y.mean()), np.full(1000, Y.mean())       # boosting: each small tree fixes what is still wrong
for round_ in range(1, 101):
    small = fit(X, Y - now, 2); now += .1 * predict(small, X); new += .1 * predict(small, Xt)
    if round_ in (1, 10, 30, 100): print(f"boosting {round_:>3}     seen {error(now, Y):5.2f}   new {error(new, Yt):5.2f}")
print("the noise alone   1.00   (nobody can do better than this)")
# endregion
