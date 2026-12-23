"""Shrink a model that really works, and see when it stops working."""
import sys, copy; sys.path.insert(0, "transformer"); sys.path.insert(0, "quant")
import numpy as np
from data import dataset
from model import Model, train, score
from quantize import quantize, restore
seen = dataset(6000, seed=1); test = dataset(2000, seed=2, skip={" ".join(w) for w, _ in seen})
# region shrink
model = Model(); train(model, seen)
original = [p.x.copy() for p in model.params()]
def shrink(bits, group):
    for p, w in zip(model.params(), original):
        p.x = w if bits == 32 else restore(*quantize(w, bits, group), w.shape)
    return score(model, test)

print(f"{sum(w.size for w in original):,} weights, trained on the door-and-key puzzle\n")
print("              one scale per table   one scale per 8 weights")
for bits in (32, 8, 6, 4, 3, 2):
    print(f"{bits:>3} bits{shrink(bits, None):>18.1%}{shrink(bits, 8):>24.1%}")
# endregion
# region part
print("\n3 bits for one part, the rest untouched (one scale per table)")
names = {"word table": [0], "output table": [1], "place table": [2], "attention": range(3, len(original))}
for name, which in names.items():
    for i, (p, w) in enumerate(zip(model.params(), original)): p.x = restore(*quantize(w, 3), w.shape) if i in which else w
    print(f"  {name:<14}{score(model, test):>7.1%}")
# endregion
