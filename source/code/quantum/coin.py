import random
from sim import *

# region coin
r = random.Random(1)
# an ordinary coin: every shake forgets the past
shake = lambda coin: r.randrange(2)
once = [shake(0) for _ in range(1000)]
twice = [shake(shake(0)) for _ in range(1000)]
a, b = once.count(0), twice.count(0)
print("ordinary coin   shaken once:", a, "heads", end="     ")
print("shaken twice:", b, "heads   (of 1000)")

one = gate(start(1), H, 0)
two = gate(one, H, 0)
a, b = measure(one, 1000)["0"], measure(two, 1000)["0"]
print("qubit           one H:      ", a, "zeros", end="     ")
print("two H:       ", b, "zeros")
# endregion
# region inside
show = lambda s: "  ".join(f"{a:+.2f}" for a in s)
print("\n                 amplitude of 0, of 1")
print("start           ", show(start(1)))
print("after one H     ", show(one))
print("after two H     ", show(two))
print(
    "\nthe way to 1 cancels:",
    f"{S * S:+.2f} {-S * S:+.2f} = {S * S - S * S:.2f}",
)
# endregion
