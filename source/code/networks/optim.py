# region valley
def slope(x, y): return x, 50 * y                                # a long valley: gentle one way, steep the other

def descend(name, rate, steps=100):
    x, y, mx, my, vx, vy = 10.0, 1.0, 0, 0, 0, 0
    for t in range(1, steps + 1):
        gx, gy = slope(x, y)
        if name == "plain":      x, y = x - rate * gx, y - rate * gy
        if name == "momentum":
            mx, my = .9 * mx + gx, .9 * my + gy;  x, y = x - rate * mx, y - rate * my
        if name == "adam":
            mx, my = .9 * mx + .1 * gx, .9 * my + .1 * gy        # which way, on average
            vx, vy = .999 * vx + .001 * gx ** 2, .999 * vy + .001 * gy ** 2      # how big, on average
            fix = lambda m, v: (m / (1 - .9 ** t)) / ((v / (1 - .999 ** t)) ** .5 + 1e-8)
            x, y = x - rate * fix(mx, vx), y - rate * fix(my, vy)
    return (x * x + 50 * y * y) / 2

for name, rate in (("plain", .001), ("plain", .03), ("plain", .05), ("momentum", .01), ("adam", .3)):
    print(f"{name:<9} rate {rate:<6} height left after 100 steps: {descend(name, rate):.3g}   (started at 75)")
# endregion
