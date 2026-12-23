flats = [(40, 18), (55, 24), (70, 31), (85, 36), (100, 44)]      # size in m², rent in thousand rupees

# region errors
def total_error(slope, base):
    return sum((slope * size + base - rent) ** 2 for size, rent in flats) / len(flats)

for slope, base in ((0.5, 0), (0.4, 0), (0.4, 3), (0.43, 0.5)):
    misses = [round(slope * size + base - rent, 1) for size, rent in flats]
    print(f"rent = {slope} × size + {base:<4} misses {str(misses):<32} error {total_error(slope, base):6.2f}")
# endregion

# region exact
n = len(flats)
mean_size = sum(s for s, _ in flats) / n
mean_rent = sum(r for _, r in flats) / n
slope = (sum((s - mean_size) * (r - mean_rent) for s, r in flats)
         / sum((s - mean_size) ** 2 for s, _ in flats))
base = mean_rent - slope * mean_size
print(f"\nbest line: rent = {slope:.3f} × size + {base:.2f}   error {total_error(slope, base):.2f}")
# endregion
