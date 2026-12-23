# (days late, months as tenant, missed the next payment?)
people = [(0, 3, 0), (1, 20, 0), (2, 30, 0), (6, 40, 0), (7, 36, 0),
          (3, 2, 1), (5, 4, 1), (6, 5, 1), (8, 6, 1), (4, 28, 0)]
names = ["days late", "months here"]

# region mixed
def mixed(group):                                                # 0 = all the same, 0.5 = half and half
    if not group: return 0
    yes = sum(p[2] for p in group) / len(group)
    return 1 - yes ** 2 - (1 - yes) ** 2

def best_question(group):
    options = []
    for f in (0, 1):
        for cut in sorted({p[f] for p in group})[1:]:
            low, high = [p for p in group if p[f] < cut], [p for p in group if p[f] >= cut]
            left_over = (len(low) * mixed(low) + len(high) * mixed(high)) / len(group)
            options.append((left_over, f, cut, low, high))
    return min(options, key=lambda o: o[0])
# endregion

# region grow
def grow(group, indent=""):
    if mixed(group) == 0:
        return print(f"{indent}-> {'will miss' if group[0][2] else 'will pay'}   ({len(group)} people)")
    _, f, cut, low, high = best_question(group)
    print(f"{indent}{names[f]} under {cut}?"); 
    print(f"{indent}  yes:"); grow(low, indent + "    ")
    print(f"{indent}  no:");  grow(high, indent + "    ")

print(f"before any question: {mixed(people):.2f}")
print(f"after the best one:  {best_question(people)[0]:.2f}\n")
grow(people)
# endregion
