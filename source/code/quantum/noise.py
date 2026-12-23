import random

# region alone
print("chance that nothing goes wrong")
print("error per step     100 steps   1,000 steps   1,000,000 steps")
for e in (0.01, 0.001, 0.000001):
    ok = 1 - e
    print(f"{e:>14.4%}{ok**100:>14.0%}", end="")
    print(f"{ok**1000:>13.0%}{ok**1_000_000:>16.0%}")


# endregion
# region copies
# keep several copies, let the majority decide
def fails(copies, e, r, tries=200_000):
    failed = 0
    for _ in range(tries):
        wrong = sum(r.random() < e for _ in range(copies))
        failed += wrong > copies // 2
    return failed / tries


r = random.Random(1)
print("\nmajority of    1 copy    3        5        7")
for e in (0.4, 0.1, 0.05, 0.01, 0.6):
    print(f"error {e:>4.0%}   ", end="")
    for copies in (1, 3, 5, 7):
        print(f"{fails(copies, e, r, 60_000):>8.2%} ", end="")
    print()
# endregion
