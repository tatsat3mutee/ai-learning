# region net
def network(x, w1, w2):
    hidden = max(0, w1 * x)                                      # one unit that ignores negatives (ReLU)
    return w2 * hidden
def loss(w1, w2): return (network(2, w1, w2) - 10) ** 2          # input 2, we want 10
# endregion

# region nudge
w1, w2, tiny = 1.0, 3.0, 0.0001
print(f"answer {network(2, w1, w2):.0f}, wanted 10, loss {loss(w1, w2):.0f}")
print(f"nudge w1: loss moves {(loss(w1 + tiny, w2) - loss(w1, w2)) / tiny:.2f} per unit")
print(f"nudge w2: loss moves {(loss(w1, w2 + tiny) - loss(w1, w2)) / tiny:.2f} per unit")
# endregion

# region chain
hidden = w1 * 2; out = w2 * hidden                               # forward: keep every value
d_out = 2 * (out - 10)                                           # how the loss changes with the answer
d_w2 = d_out * hidden                                            # answer = w2 × hidden
d_hidden = d_out * w2
d_w1 = d_hidden * 2                                              # hidden = w1 × 2
print(f"\nchain rule: w1 {d_w1:.0f}, w2 {d_w2:.0f}   (one pass, both answers)")
w1 -= 0.01 * d_w1; w2 -= 0.01 * d_w2
print(f"after one step: w1 {w1:.2f}, w2 {w2:.2f}, answer {network(2, w1, w2):.2f}, loss {loss(w1, w2):.2f}")
# endregion
