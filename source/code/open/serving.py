import random
r = random.Random(2)
waits = sorted([r.uniform(0.3, 0.9) for _ in range(970)] + [r.uniform(8, 20) for _ in range(30)])
print(f"average: {sum(waits) / 1000:.1f} s     half of people wait less than {waits[500]:.1f} s")
print(f"1 in 50 waits more than {waits[980]:.0f} s     the unluckiest waited {waits[-1]:.0f} s")
