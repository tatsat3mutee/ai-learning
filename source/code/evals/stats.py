"""Is version B really better, or did we get lucky?"""
import math, random

# region interval
def wilson(passed, n, z=1.96):
    """A 95% range for the true pass rate."""
    p = passed / n
    mid = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return mid - half, mid + half
# endregion

# region paired
def paired_test(a, b):
    """Exact McNemar test: only questions where A and B disagree carry information."""
    fixed = sum(not x and y for x, y in zip(a, b))
    broke = sum(x and not y for x, y in zip(a, b))
    n, k = fixed + broke, min(fixed, broke)
    p = min(1, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n) if n else 1.0
    return fixed, broke, p
# endregion

def questions_needed(p1, p2, power_z=0.84, z=1.96):
    """Per version, if the two are tested on different questions."""
    m = (p1 + p2) / 2
    return math.ceil((z * math.sqrt(2 * m * (1 - m)) + power_z * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) ** 2 / (p1 - p2) ** 2)

if __name__ == "__main__":
    print("same 84%, different certainty")
    for k, n in [(42, 50), (168, 200), (840, 1000)]:
        lo, hi = wilson(k, n); print(f"   {k}/{n:<5} between {lo:.0%} and {hi:.0%}")
    print("\nA passes 80 of 100, B passes 86 of 100, on the same questions")
    def pair(both, fixed, broke, neither):
        return [1]*both + [0]*fixed + [1]*broke + [0]*neither, [1]*both + [1]*fixed + [0]*broke + [0]*neither
    for label, args in [("B fixed 7, broke 1", (79, 7, 1, 13)), ("B fixed 16, broke 10", (70, 16, 10, 4))]:
        a, b = pair(*args); assert sum(a) == 80 and sum(b) == 86
        print(f"   {label:<22} p = {paired_test(a, b)[2]:.3f}")
    print("\nquestions needed to see a real improvement (separate question sets)")
    for a, b in [(.80, .90), (.80, .85), (.80, .82)]: print(f"   {a:.0%} to {b:.0%}: {questions_needed(a, b):>6,} each")
    random.seed(1); best = []
    for _ in range(2000): best.append(max(sum(random.random() < .8 for _ in range(100)) for _ in range(10)))
    print(f"\nten identical prompts, true rate 80%: the 'best' one scores {sum(best)/len(best):.1f}% on average")
    print("chance an agent passes every one of k tries:", ", ".join(f"{p:.0%} -> {p**5:.0%} at k=5" for p in (.8, .9, .98)))
