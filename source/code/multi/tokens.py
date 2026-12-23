# region tokens
def one_agent(pieces, read=8_000, own=2_000):
    """One agent reads piece after piece. Everything it has read is sent again on each turn."""
    total = history = 0
    for _ in range(pieces): history += read; total += own + history
    return total
def lead_and_helpers(pieces, read=8_000, own=2_000, turns=3, report=500):
    """Each helper reads one piece in its own context over a few turns, then reports back in 500 tokens."""
    helper = sum(own + read * t / turns for t in range(1, turns + 1))
    return round(pieces * helper + own * 2 + pieces * report)
print("pieces to read   one agent   lead + helpers   largest context: one / lead")
for n in (2, 5, 10, 20):
    print(f"{n:>14}{one_agent(n):>12,}{lead_and_helpers(n):>17,}{2000 + 8000 * n:>19,} / {2000 + 500 * n:,}")
# endregion
