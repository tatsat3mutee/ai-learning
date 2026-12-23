"""Open the trained model and read its attention weights."""
import numpy as np
from data import ID, VOCAB
from ladder import train_set
from model import Model, train

m = Model(); train(m, train_set)
words = "key red door blue cup green door".split()
scores = m(np.array([[ID[w] for w in words]])).x[0, -1]
p = np.exp(scores - scores.max()); p /= p.sum()

def show(layer, i):
    a = m.seen[layer][0, i]
    print(f"  {words[i]:<6} looks at  " + "  ".join(f"{words[j]} {a[j]:.0%}" for j in range(i + 1)))

print("Layer 1, each colour:");  [show(0, i) for i in (1, 3, 5)]
print("Layer 2, the question:"); show(1, 6)
best = np.argsort(-p)[:3]
print("Answer:", ", ".join(f"{VOCAB[i]} {p[i]:.1%}" for i in best))
