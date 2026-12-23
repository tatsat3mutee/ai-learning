# region router
# 1,000 requests: 80% easy, 20% hard. Prices per request in rupees, and how often each model is right.
SMALL = {"cost": 0.10, "easy": 0.97, "hard": 0.40}
LARGE = {"cost": 1.50, "easy": 0.98, "hard": 0.90}
easy, hard = 800, 200
def row(name, cost, right): print(f"{name:<42}₹{cost:>6,.0f}{right / 1000:>9.1%} right")

row("everything to the small model", 1000 * SMALL["cost"], easy * SMALL["easy"] + hard * SMALL["hard"])
row("everything to the large model", 1000 * LARGE["cost"], easy * LARGE["easy"] + hard * LARGE["hard"])
for quality in (0.70, 0.95):                                     # how often the router sends a request the right way
    stay_e, go_e, go_h, stay_h = easy * quality, easy * (1 - quality), hard * quality, hard * (1 - quality)
    cost = (stay_e + stay_h) * SMALL["cost"] + (go_e + go_h) * LARGE["cost"] + 1000 * 0.02
    right = stay_e * SMALL["easy"] + go_e * LARGE["easy"] + go_h * LARGE["hard"] + stay_h * SMALL["hard"]
    row(f"a router that is right {quality:.0%} of the time", cost, right)
# endregion
