import numpy as np
from size import weights

# region ex1
def attend(query, keys, values):
    s = keys @ query / len(query) ** 0.5
    a = np.exp(s - s.max()); a /= a.sum()
    return a, a @ values

keys = np.array([[2, 0], [0, 2], [1, 1]]); values = np.eye(3)
for name, q in [("door", [0, 2]), ("key", [2, 0]), ("no idea", [0, 0])]:
    print(f"{name:<8}", attend(np.array(q), keys, values)[0].round(2))
# endregion

# region ex2
def masked(scores):
    """Hide the future: set scores above the diagonal to minus infinity before the softmax."""
    n = len(scores)
    s = np.where(np.tril(np.ones((n, n), bool)), scores, -np.inf)
    a = np.exp(s - s.max(-1, keepdims=True))
    return a / a.sum(-1, keepdims=True)

print(masked(np.zeros((4, 4))).round(2))
# endregion

# region ex3
full = weights(128_256, 4096, 32, 14_336, 32, 8, 128)
own = weights(128_256, 4096, 32, 14_336, 32, 32, 128)      # every head keeps its own keys and values
per_token = lambda kv_heads: 2 * 32 * kv_heads * 128 * 2    # keys and values, layers, heads, size, 2 bytes each
print(f"weights saved by sharing: {own - full:,}")
print(f"cache per token: {per_token(8) / 1024:.0f} KB shared, {per_token(32) / 1024:.0f} KB not shared")
# endregion
