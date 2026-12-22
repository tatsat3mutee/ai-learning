"""Shrink weights to 8 and 4 bits, and see exactly what is lost."""
import numpy as np
rng = np.random.default_rng(0)

# region quant
def quantize(w, bits, group=None):
    """Store small integers plus one scale per group of numbers."""
    top = 2 ** (bits - 1) - 1                       # 127 for 8 bits, 7 for 4 bits
    x = w.reshape(-1, group) if group else w.reshape(1, -1)
    scale = np.abs(x).max(axis=1, keepdims=True) / top
    scale[scale == 0] = 1
    q = np.clip(np.round(x / scale), -top, top).astype(np.int8)
    return q, scale

def restore(q, scale, shape):
    return (q * scale).reshape(shape)
# endregion

def error(w, r): return np.linalg.norm(w - r) / np.linalg.norm(w)

if __name__ == "__main__":
    small = np.array([0.42, -0.07, 0.91, -0.63])
    q, s = quantize(small, 4)
    print("weights ", small); print("stored  ", q[0], f" scale {s[0,0]:.3f}"); print("restored", restore(q, s, 4).round(2))
    w = rng.normal(0, 0.02, (512, 512)); w[rng.integers(0, 512, 20), rng.integers(0, 512, 20)] *= 25   # a few large weights
    print("\nrelative error on 262,144 weights with 20 large ones")
    for bits in (8, 4):
        for group in (None, 512, 32):
            q, s = quantize(w, bits, group)
            size = w.size * bits / 8 + s.size * 2                    # scales kept in 16 bits
            print(f"   {bits} bits, {'one scale' if not group else f'groups of {group}':<13} error {error(w, restore(q, s, w.shape)):>6.1%}   {size/1024:>5.0f} KB")
    print("\n             16-bit    8-bit    4-bit (groups of 32)")
    for name, params in [("1.7B", 1.7e9), ("8B", 8e9), ("70B", 70e9)]:
        print(f"   {name:>5}  " + "".join(f"{params * b / 8 / 2**30:>7.1f}GB" for b in (16, 8, 4 + 16 / 32)))
