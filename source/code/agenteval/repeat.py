import random
r = random.Random(7)
# region repeat
# two agents, 50 tasks, 5 tries each. Both succeed on 70% of all tries.
steady  = [[r.random() < .70 for _ in range(5)] for _ in range(50)]                             # every task is a coin toss
divided = [[r.random() < (.98 if t < 35 else .05) for _ in range(5)] for t in range(50)]        # 35 tasks solid, 15 hopeless
for name, runs in (("agent X", steady), ("agent Y", divided)):
    tries = sum(map(sum, runs)) / 250; every = sum(all(t) for t in runs); never = sum(not any(t) for t in runs)
    print(f"{name}: {tries:.0%} of tries   always works: {every:>2}   sometimes: {50 - every - never:>2}   never: {never:>2}")
# endregion
