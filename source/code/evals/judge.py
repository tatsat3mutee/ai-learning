"""How much can you trust an automatic grader? Measure it, then correct for it."""
import random
random.seed(4)

# region trust
def trust(human, judge):
    good = [j for h, j in zip(human, judge) if h]
    bad = [j for h, j in zip(human, judge) if not h]
    catches_good = sum(good) / len(good)               # says pass when a person says pass
    catches_bad = sum(not j for j in bad) / len(bad)   # says fail when a person says fail
    agree = sum(h == j for h, j in zip(human, judge)) / len(human)
    p, q = sum(human) / len(human), sum(judge) / len(judge)
    chance = p * q + (1 - p) * (1 - q)
    return catches_good, catches_bad, agree, (agree - chance) / (1 - chance)

def corrected(observed, catches_good, catches_bad):
    """Estimate the true pass rate from what the judge reported."""
    return min(1, max(0, (observed + catches_bad - 1) / (catches_good + catches_bad - 1)))
# endregion

if __name__ == "__main__":
    human = [True] * 160 + [False] * 40
    lazy = [True] * 200                                                          # always says pass
    real = [random.random() < (0.95 if h else 0.40) for h in human]              # misses many bad answers
    print("              agrees   finds good   finds bad   kappa")
    for name, j in [("always pass", lazy), ("our judge", real)]:
        g, b, a, k = trust(human, j)
        print(f"{name:<12}{a:>8.0%}{g:>13.0%}{b:>12.0%}{k:>8.2f}")
    g, b, *_ = trust(human, real)
    print("\njudge reports   likely true pass rate")
    for seen in (0.90, 0.80, 0.70): print(f"{seen:>13.0%}{corrected(seen, g, b):>24.0%}")
