"""One small transformer with switches, so each part can be turned off to see what it was for."""
import numpy as np
from autograd import T, add, mul, matmul, flip, relu, pick, join, softmax, norm, cross_entropy
from data import VOCAB, ID, arrays

LEN = 7                                  # words in a puzzle

class Model:
    def __init__(self, look="attention", positions=True, heads=1, layers=2, mlp=False, d=16, seed=0):
        r = np.random.default_rng(seed)
        W = lambda *shape: T(r.normal(0, 0.1, shape))
        self.look, self.positions, self.heads, self.mlp, self.d = look, positions, heads, mlp, d
        self.word, self.place, self.out = W(len(VOCAB), d), W(LEN, d), W(d, len(VOCAB))
        k = d // heads
        self.layers = [dict(q=[W(d, k) for _ in range(heads)], k=[W(d, k) for _ in range(heads)],
                            v=[W(d, k) for _ in range(heads)], mix=W(d, d), up=W(d, 4 * d), down=W(4 * d, d)) for _ in range(layers)]

    # region forward
    def __call__(self, ids):
        n = ids.shape[1]
        # each word becomes a vector
        x = pick(self.word, ids)
        # plus a vector for its place
        if self.positions: x = add(x, pick(self.place, np.arange(n)))
        # word i may look at words 0..i, never ahead
        past = np.tril(np.ones((n, n), bool))
        self.seen = []
        for L in self.layers:
            if self.look != "nothing":
                h, heads = norm(x), []
                for q, k, v in zip(L["q"], L["k"], L["v"]):
                    Q, K, V = matmul(h, q), matmul(h, k), matmul(h, v)
                    score = mul(matmul(Q, flip(K)), T(K.x.shape[-1] ** -0.5))
                    # every past word counts the same
                    if self.look == "average": score = mul(score, T(0.0))
                    A = softmax(score, past); self.seen.append(A.x)
                    heads.append(matmul(A, V))
                # add what was gathered to what we had
                x = add(x, matmul(join(heads), L["mix"]))
            if self.mlp: x = add(x, matmul(relu(matmul(norm(x), L["up"])), L["down"]))
        # a score for every word in the vocabulary
        return matmul(norm(x), self.out)
    # endregion

    def params(self):
        ps = [self.word, self.out] + ([self.place] if self.positions else [])
        for L in self.layers:
            if self.look != "nothing": ps += [*L["v"], L["mix"]] + ([*L["q"], *L["k"]] if self.look == "attention" else [])
            if self.mlp: ps += [L["up"], L["down"]]
        return ps

# region train
def train(model, data, steps=2000, size=64, lr=0.003, seed=0):
    r, ps = np.random.default_rng(seed), model.params()
    m, v = [np.zeros_like(p.x) for p in ps], [np.zeros_like(p.x) for p in ps]
    x, y = arrays(data); losses = []
    for t in range(1, steps + 1):
        i = r.integers(0, len(x), size)
        # how surprised was it by the right answer?
        loss = cross_entropy(last(model(x[i])), y[i], np.ones(size))
        for p in ps: p.g = None
        # which way should each weight move?
        loss.backward(); losses.append(float(loss.x))
        # Adam, from the training chapter
        for j, p in enumerate(ps):
            m[j] = .9 * m[j] + .1 * p.g; v[j] = .999 * v[j] + .001 * p.g ** 2
            p.x -= lr * (m[j] / (1 - .9 ** t)) / (np.sqrt(v[j] / (1 - .999 ** t)) + 1e-8)
    return losses
# endregion

def last(t):
    """Only the final position answers the question."""
    def back(g):
        out = np.zeros_like(t.x); out[:, -1] = g; return (out,)
    return T(t.x[:, -1], (t,), back)

def score(model, data):
    x, y = arrays(data)
    return float((model(x).x[:, -1].argmax(-1) == y).mean())
