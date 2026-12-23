import random
r = random.Random(1)
runs = [[r.random() < 0.8 for _ in range(5)] for _ in range(200)]      # 200 tasks, 5 tries each, 80% per try
print(f"tested once:          {sum(t[0] for t in runs) / 200:.0%} of tasks pass")
print(f"tested five times:    {sum(all(t) for t in runs) / 200:.0%} of tasks pass every time")
print(f"passed at least once: {sum(any(t) for t in runs) / 200:.0%}")
