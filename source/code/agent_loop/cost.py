"""What a run costs, and why turns matter more than you expect."""
def run_cost(turns, fixed=3000, added=1500, out=300, price_in=3.0, price_out=15.0, cached=False):
    """fixed: system prompt + tool schemas + task. added: new tokens each turn (reply + tool results)."""
    tokens = dollars = 0
    for t in range(turns):
        size = fixed + t * added
        tokens += size
        if cached:              # old part read at 10% of the price, new part written at 125%
            new = fixed if t == 0 else added
            dollars += ((size - new) * 0.10 + new * 1.25) * price_in / 1e6
        else:
            dollars += size * price_in / 1e6
        dollars += out * price_out / 1e6
    return tokens, dollars

if __name__ == "__main__":
    print("turns   input tokens    no cache   with cache")
    for n in (5, 10, 20, 40, 80):
        t, plain = run_cost(n); _, cache = run_cost(n, cached=True)
        print(f"{n:>5}   {t:>12,}   ${plain:>7.2f}   ${cache:>7.2f}")
    print("\nchance that every step goes right")
    print("per step   " + "".join(f"{n:>5} steps" for n in (5, 10, 20, 40)))
    for p in (0.90, 0.95, 0.99):
        print(f"{p:>8.0%}   " + "".join(f"{p**n:>11.0%}" for n in (5, 10, 20, 40)))
