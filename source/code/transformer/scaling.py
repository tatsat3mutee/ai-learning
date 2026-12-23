"""Why the scores are divided by the square root of the vector length."""
import numpy as np
r = np.random.default_rng(0)
softmax = lambda z: np.exp(z - z.max()) / np.exp(z - z.max()).sum()
print("numbers per vector   top share, not scaled   top share, scaled")
for d in (4, 64, 1024):
    raw = np.mean([softmax(r.normal(size=(10, d)) @ r.normal(size=d)).max() for _ in range(500)])
    ok = np.mean([softmax(r.normal(size=(10, d)) @ r.normal(size=d) / d ** .5).max() for _ in range(500)])
    print(f"{d:>18}{raw:>24.0%}{ok:>20.0%}")
