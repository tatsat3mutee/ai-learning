# region law
def surprise(N, D):
    """Expected loss of a model with N weights after reading D tokens (Epoch AI's fit, 2024)."""
    return 1.8172 + 482.01 / N ** 0.3478 + 2085.43 / D ** 0.3658

def best(work):
    """Reading one token costs about 6 calculations per weight. Spend a fixed amount of work as well as possible."""
    sizes = [10 ** (k / 100) for k in range(700, 1300)]
    N = min(sizes, key=lambda N: surprise(N, work / (6 * N)))
    return N, work / (6 * N)
# endregion
# region table
def short(x):
    for size, name in ((1e12, "T"), (1e9, "B"), (1e6, "M")):
        if x >= size: return f"{x / size:.3g}{name}"
if __name__ == "__main__":
    print(f"{'calculations':>13}{'weights':>10}{'tokens':>9}{'tokens per weight':>20}{'loss':>7}")
    for work in (1e19, 1e21, 1e23, 6 * 70e9 * 1.4e12, 1e25):
        N, D = best(work); print(f"{work:>13.1e}{short(N):>10}{short(D):>9}{D / N:>20.0f}{surprise(N, D):>7.2f}")
    print("\nsame work, badly spent:")
    for N in (7e9, 700e9):
        D = 5.88e23 / (6 * N); print(f"{5.88e23:>13.1e}{short(N):>10}{short(D):>9}{D / N:>20.1f}{surprise(N, D):>7.2f}")
# endregion
