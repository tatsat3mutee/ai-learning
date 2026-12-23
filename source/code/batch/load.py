import random
# region load
def simulate(per_second, seats, step=0.03, seconds=300, seed=1):
    """People arrive at random. Each needs 50 to 350 tokens. One step gives every seated person one token."""
    r = random.Random(seed); arrivals, t = [], 0
    while t < seconds: t += r.expovariate(per_second); arrivals.append((t, r.randint(50, 350)))
    now, waiting, seated, waits = 0.0, arrivals[::-1], [], []
    while (waiting or seated) and now < seconds * 3:
        while waiting and waiting[-1][0] <= now and len(seated) < seats:
            came, need = waiting.pop(); seated.append(need); waits.append(now - came)
        seated = [n - 1 for n in seated if n > 1]
        now += step * (1 + len(seated) / 100)                    # a fuller batch makes each step slightly slower
    waits.sort(); return waits[len(waits) // 2], waits[int(len(waits) * .99)]
print("people per second   half wait under   99 in 100 wait under")
for rate in (2, 3, 3.5, 4, 5): m, p = simulate(rate, 32); print(f"{rate:>17}{m:>17.1f} s{p:>20.1f} s")
# endregion
