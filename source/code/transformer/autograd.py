"""A very small automatic-differentiation engine on NumPy arrays, so we can train without PyTorch."""
import numpy as np

class T:
    def __init__(self, x, parents=(), back=None):
        self.x, self.g = np.asarray(x, float), None
        self.parents, self.back = parents, back

    def backward(self):
        order, seen = [], set()
        def visit(t):
            if id(t) in seen: return
            seen.add(id(t)); [visit(p) for p in t.parents]; order.append(t)
        visit(self)
        self.g = np.ones_like(self.x)
        for t in reversed(order):
            if t.back:
                for p, g in zip(t.parents, t.back(t.g)):
                    p.g = g if p.g is None else p.g + g

def fit(g, shape):                      # undo broadcasting: sum over the axes that were stretched
    while g.ndim > len(shape): g = g.sum(0)
    for i, n in enumerate(shape):
        if n == 1 and g.shape[i] != 1: g = g.sum(i, keepdims=True)
    return g

def add(a, b): return T(a.x + b.x, (a, b), lambda g: (fit(g, a.x.shape), fit(g, b.x.shape)))
def mul(a, b): return T(a.x * b.x, (a, b), lambda g: (fit(g * b.x, a.x.shape), fit(g * a.x, b.x.shape)))
def matmul(a, b):
    return T(a.x @ b.x, (a, b), lambda g: (fit(g @ b.x.swapaxes(-1, -2), a.x.shape), fit(a.x.swapaxes(-1, -2) @ g, b.x.shape)))
def flip(a): return T(a.x.swapaxes(-1, -2), (a,), lambda g: (g.swapaxes(-1, -2),))
def relu(a): return T(np.maximum(a.x, 0), (a,), lambda g: (g * (a.x > 0),))
def pick(table, ids):
    def back(g):
        out = np.zeros_like(table.x); np.add.at(out, ids, g); return (out,)
    return T(table.x[ids], (table,), back)
def join(ts):
    cuts = np.cumsum([t.x.shape[-1] for t in ts])[:-1]
    return T(np.concatenate([t.x for t in ts], -1), tuple(ts), lambda g: tuple(np.split(g, cuts, -1)))
def softmax(a, mask=None):
    z = a.x if mask is None else np.where(mask, a.x, -1e9)
    p = np.exp(z - z.max(-1, keepdims=True)); p /= p.sum(-1, keepdims=True)
    return T(p, (a,), lambda g: (p * (g - (g * p).sum(-1, keepdims=True)),))
def norm(a, eps=1e-5):
    m = a.x.mean(-1, keepdims=True); s = np.sqrt(((a.x - m) ** 2).mean(-1, keepdims=True) + eps); y = (a.x - m) / s
    return T(y, (a,), lambda g: ((g - g.mean(-1, keepdims=True) - y * (g * y).mean(-1, keepdims=True)) / s,))
def cross_entropy(logits, target, weight):
    p = np.exp(logits.x - logits.x.max(-1, keepdims=True)); p /= p.sum(-1, keepdims=True)
    n = weight.sum(); hot = np.eye(p.shape[-1])[target]
    loss = -(np.log((p * hot).sum(-1) + 1e-12) * weight).sum() / n
    return T(loss, (logits,), lambda g: (g * (p - hot) * weight[..., None] / n,))
