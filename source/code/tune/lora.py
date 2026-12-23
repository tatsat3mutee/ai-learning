import numpy as np
from sklearn.datasets import load_digits
# region data
d = load_digits(); r = np.random.default_rng(0); order = r.permutation(len(d.data))
X, Y = d.data[order] / 16, d.target[order]                       # 1,797 tiny pictures of handwritten digits
mirror = lambda x: x.reshape(-1, 8, 8)[:, :, ::-1].reshape(-1, 64)      # the new job: the same digits, seen in a mirror
# endregion
# region model
def forward(p, x, lora=None):
    W1 = p["W1"] + (lora["A1"] @ lora["B1"] if lora else 0); W2 = p["W2"] + (lora["A2"] @ lora["B2"] if lora else 0)
    h1 = np.maximum(0, x @ W1 + p["b1"]); h2 = np.maximum(0, h1 @ W2 + p["b2"]); return h1, h2, h2 @ p["W3"] + p["b3"]
def grads(p, x, y, lora=None):
    h1, h2, s = forward(p, x, lora); e = np.exp(s - s.max(1, keepdims=True)); e /= e.sum(1, keepdims=True); e[np.arange(len(y)), y] -= 1; e /= len(y)
    W2 = p["W2"] + (lora["A2"] @ lora["B2"] if lora else 0)
    g2 = e @ p["W3"].T * (h2 > 0); g1 = g2 @ W2.T * (h1 > 0)
    return dict(W3=h2.T @ e, b3=e.sum(0), W2=h1.T @ g2, b2=g2.sum(0), W1=x.T @ g1, b1=g1.sum(0))
def train(p, x, y, rate, steps, lora=None):
    for _ in range(steps):
        i = r.integers(0, len(y), min(64, len(y))); g = grads(p, x[i], y[i], lora)
        if lora is None:
            for k in p: p[k] = p[k] - rate * g[k]
        # region thin
        else:                                                    # the big tables stay frozen; only the thin ones move
            for n in "12":
                A, B, G = lora["A" + n], lora["B" + n], g["W" + n]
                lora["A" + n], lora["B" + n] = A - rate * G @ B.T, B - rate * A.T @ G
        # endregion
right = lambda p, x, y, lora=None: (forward(p, x, lora)[2].argmax(1) == y).mean()
# endregion
# region run
H = 256
base = dict(W1=r.normal(0, .15, (64, H)), b1=np.zeros(H), W2=r.normal(0, .08, (H, H)), b2=np.zeros(H), W3=r.normal(0, .08, (H, 10)), b3=np.zeros(10))
train(base, X[:1000], Y[:1000], .2, 3000)
old_x, old_y, new_x, new_y = X[1400:], Y[1400:], mirror(X[1400:]), Y[1400:]
small_x, small_y = mirror(X[1000:1200]), Y[1000:1200]            # 200 examples of the new job
size = lambda q: sum(v.size for v in q.values())
print(f"{'':<26}numbers trained   mirrored digits   normal digits")
print(f"{'before tuning':<26}{'-':>15}{right(base, new_x, new_y):>18.0%}{right(base, old_x, old_y):>16.0%}")
full = dict(base); train(full, small_x, small_y, .1, 1500)
print(f"{'all weights trained':<26}{size(full):>15,}{right(full, new_x, new_y):>18.0%}{right(full, old_x, old_y):>16.0%}")
for k in (1, 4, 16):
    lora = dict(A1=r.normal(0, .1, (64, k)), B1=np.zeros((k, H)), A2=r.normal(0, .1, (H, k)), B2=np.zeros((k, H)))
    train(base, small_x, small_y, .1, 3000, lora)
    print(f"{f'LoRA, rank {k}':<26}{size(lora):>15,}{right(base, new_x, new_y, lora):>18.0%}{right(base, old_x, old_y, lora):>16.0%}")
print(f"{'LoRA switched off':<26}{0:>15}{right(base, new_x, new_y):>18.0%}{right(base, old_x, old_y):>16.0%}")
# endregion
