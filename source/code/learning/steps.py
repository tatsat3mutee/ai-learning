flats = [(40, 18), (55, 24), (70, 31), (85, 36), (100, 44)]

# region steps
def train(rate, steps):
    slope, seen = 0.0, []
    for _ in range(steps):
        seen.append(slope)
        push = sum((slope * s - r) * s for s, r in flats) / len(flats)   # the gradient
        slope -= rate * push
    return seen

for rate in (0.00002, 0.0001, 0.0003, 0.0004):
    print(f"rate {rate:.5f}:", "  ".join(f"{x:7.3f}" for x in train(rate, 7)))
# endregion
