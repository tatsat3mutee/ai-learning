import random
# region long
def run(steps, right=.98, notices=0.0, r=random.Random(1)):
    """Each step works 98% of the time. A noticed mistake is repaired with one more try."""
    for _ in range(steps):
        if r.random() < right: continue
        if r.random() < notices and r.random() < right: continue
        return False
    return True
rate = lambda *a: sum(run(*a) for _ in range(20000)) / 20000
print("steps in the task     never checks   checks, notices 90%")
for n in (5, 20, 50, 200): print(f"{n:>17}{rate(n):>17.0%}{rate(n, .98, .9):>22.0%}")
# endregion
