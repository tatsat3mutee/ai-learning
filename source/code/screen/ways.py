# region ways
# book one meeting room, three ways. Tokens per look are assumptions; check your model's image pricing.
WAYS = {"an API call": dict(steps=2, look=300, act=80, secs=1), "reading the page as text": dict(steps=9, look=2500, act=80, secs=4), "screenshots": dict(steps=14, look=1600, act=80, secs=6)}
FIXED = 2000
for name, w in WAYS.items():
    read = sum(FIXED + w["look"] * k for k in range(1, w["steps"] + 1))           # every earlier look is sent again
    cost = (read * 3 + w["steps"] * w["act"] * 15) / 1e6
    print(f"{name:<26}{w['steps']:>3} steps{read:>9,} tokens read   {cost * 100:>5.1f}¢   {w['steps'] * w['secs']:>3} s   works {0.98 ** w['steps']:.0%} at 98% per step")
# endregion
