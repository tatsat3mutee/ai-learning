import random
# region storm
def outage(jitter, clients=1000, seconds=60, back_at=20, capacity=60, seed=1):
    """A service is down for 20 seconds, then can serve 60 calls a second. 1,000 clients keep retrying."""
    r = random.Random(seed); due = [(0, 0)] * clients; worst = 0; done_at = None
    for now in range(seconds * 4):
        calling = [d for d in due if d[0] <= now]; due = [d for d in due if d[0] > now]
        if now >= back_at: worst = max(worst, len(calling))
        served = capacity if now >= back_at else 0
        for _, tries in calling[served:]:
            wait = min(32, 2 ** tries)                            # 1, 2, 4, 8 ... at most 32 seconds
            due.append((now + (max(1, round(r.uniform(0, wait))) if jitter else wait), tries + 1))
        if not due: done_at = now; break
    return worst, done_at
for name, j in (("same waits", False), ("random waits", True)):
    worst, end = outage(j); print(f"{name:<13} busiest second: {worst:>4} calls at once   everyone served after {end if end else 'more than 240'} s")
# endregion
