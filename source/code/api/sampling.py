"""What temperature and top-p do to one choice."""
import numpy as np
words = ["Paris", "Lyon", "France", "the", "banana"]
scores = np.array([5.0, 3.5, 3.0, 2.0, -1.0])

# region sample
def probabilities(scores, temperature=1.0, top_p=1.0):
    z = scores / temperature
    p = np.exp(z - z.max()); p /= p.sum()
    order = np.argsort(-p)
    keep = np.cumsum(p[order]) - p[order] < top_p        # keep words until top_p is covered
    p[order[~keep]] = 0
    return p / p.sum()
# endregion

if __name__ == "__main__":
    print(f"{'':>18}" + "".join(f"{w:>8}" for w in words))
    for t, k in [(1.0, 1.0), (0.2, 1.0), (1.8, 1.0), (1.0, 0.9)]:
        print(f"temp {t}  top_p {k}" + "".join(f"{x:>8.1%}" for x in probabilities(scores, t, k)))
