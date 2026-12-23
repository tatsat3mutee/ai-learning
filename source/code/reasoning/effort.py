# region effort
# from an imagined test run: 200 easy and 200 hard tasks at each setting. Yours will differ: measure them.
RUNS = {"low": dict(easy=.95, hard=.42, think=300), "medium": dict(easy=.96, hard=.63, think=2_000), "high": dict(easy=.96, hard=.74, think=9_000), "max": dict(easy=.95, hard=.76, think=40_000)}
PRICE, ANSWER, SPEED = 15 / 1e6, 400, 80                          # dollars per written token, tokens in the answer, tokens a second
print("          easy                     hard                     wait")
print("          right   ¢ per right      right   ¢ per right")
for name, x in RUNS.items():
    cost = (x["think"] + ANSWER) * PRICE * 100
    print(f"{name:<10}{x['easy']:>5.0%}{cost / x['easy']:>14.1f}{x['hard']:>11.0%}{cost / x['hard']:>14.1f}{(x['think'] + ANSWER) / SPEED:>9.0f} s")
# endregion
