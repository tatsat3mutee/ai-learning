flats = [(40, 18), (55, 24), (70, 31), (85, 36), (100, 44)]      # size in m², rent in thousand rupees

slope = 0.0                                                      # first guess: size doesn't matter
for step in range(6):
    errors = [slope * size - rent for size, rent in flats]
    print(f"step {step}: rent = {slope:.3f} × size   average miss {sum(map(abs, errors)) / 5:5.2f} thousand")
    push = sum(e * size for e, (size, _) in zip(errors, flats)) / 5   # which way would shrink the misses?
    slope -= 0.0001 * push
print(f"\na new flat of 60 m²: about {slope * 60:.0f} thousand")
