import math
from sim import *


# region grover
def search(n, marked, rounds, show=False):
    s = start(n)
    # every answer equally likely
    for q in range(n):
        s = gate(s, H, q)
    for k in range(rounds + 1):
        if show:
            print(
                f"round {k}: ",
                "  ".join(f"{a:+.2f}" for a in s),
                f"   chance of the right one {s[marked] ** 2:.0%}",
            )
        if k == rounds:
            break
        # 1. the question: turn the sign of the right one
        s[marked] = -s[marked]
        # 2. mirror everything at the average
        mean = sum(s) / len(s)
        s = [2 * mean - a for a in s]
    return s[marked] ** 2


print("8 doors, the prize is behind door 5\n")
search(3, 5, 4, show=True)
# endregion
# region scale
print(
    "\n     doors   classical, on average   quantum questions   chance"
)
for n in (4, 8, 12, 16):
    N = 2**n
    k = round(math.pi / 4 * math.sqrt(N) - 0.5)
    chance = math.sin((2 * k + 1) * math.asin(1 / math.sqrt(N))) ** 2
    print(f"{N:>10,}{N // 2:>18,}{k:>20,}{chance:>14.1%}")
# endregion
