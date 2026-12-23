week = {"English": [(930, 1000), (926, 1000)], "Hindi": [(91, 100), (58, 100)]}      # (good answers, all answers)
total = lambda i: sum(v[i][0] for v in week.values()) / sum(v[i][1] for v in week.values())
print(f"everyone   before {total(0):.0%}   after {total(1):.0%}")
for who, (b, a) in week.items(): print(f"{who:<10} before {b[0] / b[1]:.0%}   after {a[0] / a[1]:.0%}")
