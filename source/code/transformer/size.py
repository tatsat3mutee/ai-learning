"""Count the weights in a transformer from its published settings, and the work a long prompt costs."""

# region size
def weights(vocab, width, layers, mlp, heads, kv_heads, head_size):
    """Llama-style: shared key/value heads, a gated MLP with three matrices, no biases."""
    attention = width * heads * head_size + 2 * width * kv_heads * head_size + heads * head_size * width
    feed_forward = 3 * width * mlp
    norms = 2 * width
    return 2 * vocab * width + layers * (attention + feed_forward + norms) + width
# endregion

if __name__ == "__main__":
    n = weights(vocab=128_256, width=4096, layers=32, mlp=14_336, heads=32, kv_heads=8, head_size=128)
    print(f"Llama 3.1 8B: {n:,} weights")
    print("\nprompt length   pairs of words compared, per head and layer")
    for t in (1_000, 10_000, 100_000): print(f"{t:>13,}   {t * (t + 1) // 2:>14,}")
