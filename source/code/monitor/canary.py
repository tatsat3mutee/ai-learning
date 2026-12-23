import random
# region canary
def simulate(bad_rate, seed, normal=0.04, share=0.05, per_hour=2000, hours=24):
    """Send 5% of traffic to the new version. Stop when its complaints are clearly above normal."""
    r = random.Random(seed); n = bad = 0
    for hour in range(1, hours + 1):
        k = int(per_hour * share); n += k; bad += sum(r.random() < bad_rate for _ in range(k))
        usual = normal * n; limit = usual + 3 * (usual * (1 - normal)) ** .5        # three standard deviations
        if bad > limit: return hour, bad
    return None, bad
print("complaints   stopped (of 200 tries)   typical hour   people hit   if sent to everyone at once")
for rate in (0.04, 0.06, 0.08, 0.15):
    res = [simulate(rate, s) for s in range(200)]; stops = sorted(h for h, _ in res if h)
    hour = stops[len(stops) // 2] if stops else None; hit = sorted(b for h, b in res if h)
    print(f"{rate:>10.0%}{len(stops):>16}{str(hour or '-'):>21}{hit[len(hit) // 2] if hit and rate > .04 else '-':>13}{round(rate * 2000 * hour) if rate > .04 else '-':>18}")
# endregion
