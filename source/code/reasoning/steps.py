"""The same small network, asked to answer at once or to write down each step."""
import numpy as np
r = np.random.default_rng(0)
onehot = lambda d: np.eye(10)[d].reshape(len(d), -1)
# region net
def train(X, y, hidden=64, steps=4000, rate=.01):
    W = [r.normal(0, .1, (X.shape[1], hidden)), np.zeros(hidden), r.normal(0, .1, (hidden, 10)), np.zeros(10)]
    m, v = [0 * w for w in W], [0 * w for w in W]
    for t in range(1, steps + 1):
        i = r.integers(0, len(X), 128); h = np.maximum(0, X[i] @ W[0] + W[1]); s = h @ W[2] + W[3]
        p = np.exp(s - s.max(1, keepdims=True)); p /= p.sum(1, keepdims=True); p[np.arange(128), y[i]] -= 1; p /= 128
        g = p @ W[2].T * (h > 0)
        for j, d in enumerate((X[i].T @ g, g.sum(0), h.T @ p, p.sum(0))):
            m[j] = .9 * m[j] + .1 * d; v[j] = .999 * v[j] + .001 * d * d
            W[j] = W[j] - rate * (m[j] / (1 - .9 ** t)) / (np.sqrt(v[j] / (1 - .999 ** t)) + 1e-8)
    return lambda X: (np.maximum(0, X @ W[0] + W[1]) @ W[2] + W[3]).argmax(1)
# endregion
# region compare
def last_digit(n, count): d = r.integers(0, 10, (count, n)); return d, d.sum(1) % 10      # last digit of the sum of n digits
pairs, y = last_digit(2, 5000); one_step = train(onehot(pairs), y)                          # learns only: digit + digit

print("last digit of a sum     answer at once    write each step")
for n in (2, 3, 4, 6):
    d, y = last_digit(n, 5000); at_once = train(onehot(d), y)
    d, y = last_digit(n, 2000)
    note = d[:, 0]
    for k in range(1, n): note = one_step(onehot(np.stack([note, d[:, k]], 1)))             # use the last note, write a new one
    print(f"{n} numbers{(at_once(onehot(d)) == y).mean():>25.0%}{(note == y).mean():>19.0%}")
# endregion
