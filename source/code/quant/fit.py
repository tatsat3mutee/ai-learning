# region fit
def fits(params_b, bits, context, layers, kv_heads, head=128, memory=16, reserved=5, speed=100):
    weights = params_b * (bits + 0.5 if bits < 8 else bits) / 8          # GB; small groups need about half a bit extra
    notes = 2 * layers * kv_heads * head * 2 * context / 1e9             # the KV cache at 16 bits
    left = memory - reserved - weights - notes
    return weights, notes, left, speed / weights
print("a laptop with 16 GB, 5 GB of it in use, reading 100 GB per second")
print(f"{'':<28}weights   notes    left    at most")
for name, p, layers, kv in (("3B model", 3.2, 28, 8), ("8B model", 8.0, 32, 8), ("14B model", 14.8, 40, 8)):
    for bits in (16, 8, 4):
        w, n, left, s = fits(p, bits, 8000, layers, kv)
        print(f"{name:<10} {bits:>2} bits, 8k text  {w:>6.1f}{n:>8.1f}{left:>8.1f}   " + (f"{s:>4.0f} tokens/s" if left > 0 else "   doesn't fit"))
# endregion
