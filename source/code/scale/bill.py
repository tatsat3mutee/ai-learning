# region bill
P = {"fresh": 3.00, "cached": 0.30, "out": 15.00}                # dollars per million tokens
def month(system, history, passages, out, cached=0, calls=1_000_000, small=0, small_price=.15):
    fresh = system + history + passages - cached
    one = (fresh * P["fresh"] + cached * P["cached"] + out * P["out"]) / 1e6
    return calls * one * (1 - small + small * small_price)
steps = [("as it is", dict(system=3000, history=4000, passages=5000, out=600)),
 ("+ cache the fixed beginning", dict(system=3000, history=4000, passages=5000, out=600, cached=3000)),
 ("+ send 5 passages, not 12", dict(system=3000, history=4000, passages=2100, out=600, cached=3000)),
 ("+ shorten old messages", dict(system=3000, history=1500, passages=2100, out=600, cached=3000)),
 ("+ ask for short answers", dict(system=3000, history=1500, passages=2100, out=300, cached=3000)),
 ("+ easy half to a small model", dict(system=3000, history=1500, passages=2100, out=300, cached=3000, small=.5))]
last = None
for name, s in steps:
    m = month(**s); print(f"{name:<32}${m:>7,.0f}{'' if last is None else f'   -{1 - m / last:.0%}'}"); last = m
# endregion
