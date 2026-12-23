from math import exp, log
# minutes late in the last month's payments, and did the tenant miss the next one?
days_late = [0, 1, 2, 3, 5, 6, 8, 9]
missed    = [0, 0, 0, 1, 0, 1, 1, 1]

# region squash
def chance(score): return 1 / (1 + exp(-score))                  # any number in, 0 to 1 out
for score in (-4, -1, 0, 1, 4): print(f"score {score:>2} -> {chance(score):.2f}")
# endregion

# region train
weight, base = 0.0, 0.0
for step in range(20_000):
    wrong = [chance(weight * d + base) - m for d, m in zip(days_late, missed)]
    weight -= 0.05 * sum(w * d for w, d in zip(wrong, days_late)) / 8
    base   -= 0.05 * sum(wrong) / 8
print(f"\nscore = {weight:.2f} × days late {base:+.2f}")
for d in (1, 4, 8): print(f"{d} days late: {chance(weight * d + base):.0%} chance of missing the next payment")
# endregion

# region surprise
print()
for said in (0.9, 0.5, 0.1, 0.01): print(f"it happened, and you had said {said:>4.0%}: penalty {-log(said):.2f}")
# endregion
