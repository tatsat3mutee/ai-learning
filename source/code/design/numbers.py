# region numbers
def plan(name, daily, tokens_in, tokens_out, seconds_each, peak=4, price_in=3.0, price_out=15.0, cached=0.0):
    avg = daily / 86400; top = avg * peak
    busy = top * seconds_each                                    # Little's law: arrivals per second × time inside
    money = daily * 30 * (tokens_in * (price_in * (1 - cached) + price_in * .1 * cached) + tokens_out * price_out) / 1e6
    print(f"{name:<24}{avg:>7.1f}{top:>8.1f}{busy:>12.0f}{money:>14,.0f}")
print(f"{'':<24}{'avg/s':>7}{'peak/s':>8}{'in progress':>12}{'$ a month':>14}")
plan("document assistant", 100_000, 4_000, 300, 6)
plan("  ... prompt cached 40%", 100_000, 4_000, 300, 6, cached=.4)
plan("coding agent", 5_000, 600_000, 8_000, 240)
plan("  ... prompt cached 85%", 5_000, 600_000, 8_000, 240, cached=.85)
# endregion
