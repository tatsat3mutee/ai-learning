import random
# region tests
def service(i): return 10.0 if 200 <= i < 201 else 0.05          # normally 50 ms. One request hangs for 10 seconds.
def polite(total=1000):
    """Send a request, wait for the answer, send the next one."""
    return [service(i) for i in range(total)]
def real(total=1000, every=0.1):
    """People arrive every 100 ms, whether the server is stuck or not."""
    free, waits = 0.0, []
    for i in range(total):
        came = i * every; start = max(came, free); free = start + service(i); waits.append(free - came)
    return waits
pick = lambda w, p: sorted(w)[int(len(w) * p)]
for name, w in (("one after another", polite()), ("people keep coming", real())):
    print(f"{name:<20} p50 {pick(w, .5):5.2f} s   p95 {pick(w, .95):5.2f} s   p99 {pick(w, .99):5.2f} s   waited over 1 s: {sum(x > 1 for x in w)}")
# endregion
