import numpy as np
r = np.random.default_rng(0)
# region deep
def first_layer_push(layers, bend, scale, skip=False):
    """Send a signal down a deep network and measure how much correction reaches the first layer."""
    width, x = 100, r.normal(0, 1, 100); kept = []
    for _ in range(layers):
        W = r.normal(0, scale, (width, width)); z = W @ x
        new = 1 / (1 + np.exp(-z)) if bend == "sigmoid" else np.maximum(0, z)
        slope = new * (1 - new) if bend == "sigmoid" else (z > 0) * 1.0
        kept.append((W, slope)); x = x + new if skip else new
    push = r.normal(0, 1, width); start = np.linalg.norm(push)
    for W, slope in reversed(kept):
        back = W.T @ (push * slope); push = push + back if skip else back
    return np.linalg.norm(push) / start

good = np.sqrt(2 / 100)                                          # He initialisation: sqrt(2 / inputs)
print("layers   sigmoid    ReLU, weights too big   ReLU, right size")
for n in (2, 10, 30):
    print(f"{n:>6}{first_layer_push(n, 'sigmoid', .1):>10.0e}{first_layer_push(n, 'relu', .3):>25.0e}{first_layer_push(n, 'relu', good):>19.2f}")
# endregion
