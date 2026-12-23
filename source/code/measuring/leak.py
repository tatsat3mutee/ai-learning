import numpy as np
r = np.random.default_rng(0)
# region leak
X = r.normal(0, 1, (100, 5000)); y = r.integers(0, 2, 100)       # pure noise: nothing here predicts anything

def pick(X, y): return np.argsort(-abs(np.corrcoef(X.T, y)[-1, :-1]))[:20]           # 20 most "useful" columns
def score(X, y, choose_inside):
    right = 0; best = None if choose_inside else pick(X, y)
    for i in range(0, 100, 10):                                  # train on 90, test on 10, ten times
        test = np.arange(i, i + 10); train = np.setdiff1d(np.arange(100), test)
        cols = pick(X[train], y[train]) if choose_inside else best
        a, b = (X[train][:, cols][y[train] == k].mean(0) for k in (0, 1))
        near_b = ((X[test][:, cols] - b) ** 2).sum(1) < ((X[test][:, cols] - a) ** 2).sum(1)
        right += (near_b == y[test]).sum()
    return right
print(f"columns chosen using all rows:       {score(X, y, False)}% right")
print(f"columns chosen from training rows:   {score(X, y, True)}% right")
# endregion
