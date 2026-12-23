import numpy as np
X = np.array([[0, 0], [0, 1], [1, 0], [1, 1]], float)            # member, coupon
Y = np.array([[0], [1], [1], [0]], float)                        # discount for one, not both
squash = lambda z: 1 / (1 + np.exp(-z))
# region train
def train(hidden, seed=1, steps=5000, rate=1.0, show=False):
    r = np.random.default_rng(seed)
    W1, b1 = r.normal(0, 1, (2, hidden)), np.zeros(hidden)
    W2, b2 = r.normal(0, 1, (hidden, 1)), np.zeros(1)
    for step in range(steps + 1):
        h = squash(X @ W1 + b1); p = squash(h @ W2 + b2)         # forward
        if step in (0, 100, 500, 1000, 5000) and show:
            print(f"step {step:>4}: answers {np.round(p.ravel(), 2)}")
        d_out = (p - Y) / 4                                      # backward: start from the mistake
        d_hid = d_out @ W2.T * h * (1 - h)                       # pass the blame back one layer
        W2 -= rate * h.T @ d_out; b2 -= rate * d_out.sum(0)
        W1 -= rate * X.T @ d_hid; b1 -= rate * d_hid.sum(0)
    return ((p > .5) == Y).all()
# endregion
if __name__ == "__main__":
    print("wanted               [0.   1.   1.   0.  ]"); train(4, show=True); print()
    for h in (1, 2, 4, 8):
        print(f"{h} hidden units: learned it from {sum(train(h, s) for s in range(20)):>2} of 20 random starts")
