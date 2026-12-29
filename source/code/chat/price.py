# region price
PEAK = 989e12          # calculations per second, one H100 on paper (16-bit numbers)
USED = 1 / 3           # the share you get in practice, as a first guess
DOLLARS = 3            # per GPU hour; put in today's price

def gpu_hours(active_weights, tokens):
    return 6 * active_weights * tokens / (PEAK * USED) / 3600

RUNS = [  # name, weights used per token, tokens read, GPU hours the makers published
    ("Llama 3.1 8B",       8e9,   15e12,   1.46e6),
    ("Llama 3.1 405B",     405e9, 15.6e12, 30.84e6),
    ("DeepSeek-V3",        37e9,  14.8e12, 2.788e6),
]
print(f"{'':<16}{'our estimate':>14}{'published':>12}{'published, at $3':>19}")
for name, n, d, real in RUNS:
    print(f"{name:<16}{gpu_hours(n, d) / 1e6:>10.2f}M h{real / 1e6:>10.2f}M h{'$' + format(real * DOLLARS / 1e6, '.0f') + 'M':>17}")
# endregion
