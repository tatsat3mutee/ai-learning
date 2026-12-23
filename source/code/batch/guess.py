# region guess
def speedup(accept, k, small_cost=0.08):
    """k guesses from a small model, then one check by the large model (which costs 1)."""
    words = (1 - accept ** (k + 1)) / (1 - accept)               # on average, including the one the large model adds
    return words / (1 + k * small_cost)
print("guesses are right     1 guess   3 guesses   5 guesses   8 guesses")
for a in (0.3, 0.5, 0.7, 0.9): print(f"{a:>10.0%}        " + "".join(f"{speedup(a, k):>11.2f}x" for k in (1, 3, 5, 8)))
# endregion
