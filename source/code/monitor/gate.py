# region gate
# the same 200 test tasks, before and after a prompt change
slices = {"refunds": (38, 40, 31), "shipping": (52, 60, 57), "account": (88, 100, 95)}   # (right before, tasks, right after)
before, after = sum(v[0] for v in slices.values()), sum(v[2] for v in slices.values())
print(f"overall {before / 2:.1f}% -> {after / 2:.1f}%   looks {'better' if after > before else 'worse'}")
for name, (b, n, a) in slices.items():
    drop = (b - a) / n
    print(f"  {name:<9}{b / n:>5.0%} -> {a / n:>4.0%}   {'BLOCK: fell more than 5 points' if drop > .05 else 'ok'}")
# endregion
