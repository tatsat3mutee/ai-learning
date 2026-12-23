"""Attention on its own can't tell 'dog bites man' from 'man bites dog'."""
import numpy as np
r = np.random.default_rng(1)
vec = {w: r.normal(size=8) for w in ("dog", "bites", "man", "?")}
place = r.normal(size=(4, 8))
Q, K, V = (r.normal(size=(8, 8)) for _ in range(3))

def last_word_sees(words, with_place):
    x = np.array([vec[w] for w in words]) + (place if with_place else 0)
    s = (x @ K.T) @ (Q @ x[-1]) / 8 ** .5
    a = np.exp(s - s.max()); a /= a.sum()
    return a @ (x @ V.T)

for with_place in (False, True):
    a = last_word_sees(["dog", "bites", "man", "?"], with_place)
    b = last_word_sees(["man", "bites", "dog", "?"], with_place)
    print(f"places added: {with_place!s:<6} same result for both sentences: {np.allclose(a, b)}")
