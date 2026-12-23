import time, numpy as np
# region together
W = np.random.default_rng(0).normal(size=(6000, 6000)).astype(np.float32)     # one layer of weights: 144 MB, larger than the CPU's cache
X = np.random.default_rng(1).normal(size=(6000, 64)).astype(np.float32)       # 64 words

def best_of(f, n=3):
    times = []
    for _ in range(n): t = time.perf_counter(); f(); times.append(time.perf_counter() - t)
    return min(times)
one_by_one = best_of(lambda: [W @ X[:, i] for i in range(64)])
at_once = best_of(lambda: W @ X)
print(f"64 words one by one:  {one_by_one * 1000:4.0f} ms\n64 words at once:     {at_once * 1000:4.0f} ms   ({one_by_one / at_once:.0f} times faster)")
print("the same multiplications, the same answers:", np.allclose(np.stack([W @ X[:, i] for i in range(4)], 1), (W @ X)[:, :4], atol=.05))
# endregion
