import random
r = random.Random(4)
# region threshold
# 20 frauds score high on average, 980 good payments score low, and they overlap
pay = [(min(99, max(1, r.gauss(72, 15))), 1) for _ in range(20)] + [(min(99, max(1, r.gauss(30, 15))), 0) for _ in range(980)]
MISS, ALARM = 5000, 150                                          # rupees: a missed fraud, a customer wrongly blocked

print("block above   caught   false alarms   precision   recall     cost")
for line in (30, 45, 55, 65, 80, 100):
    tp = sum(s >= line and f for s, f in pay); fp = sum(s >= line and not f for s, f in pay)
    print(f"{line:>11}{tp:>9}{fp:>15}{tp / (tp + fp) if tp + fp else 0:>12.0%}{tp / 20:>9.0%}{(20 - tp) * MISS + fp * ALARM:>9,}")
# endregion
