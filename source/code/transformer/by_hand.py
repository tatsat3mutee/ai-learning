"""One attention step with numbers small enough to check on paper."""
import numpy as np
np.set_printoptions(precision=2, suppress=True)

# region hand
words = ["red", "blue", "green"]
# what the question "door" is looking for
query = np.array([0, 2])
# what each colour says it belongs to
keys = np.array([[2, 0], [0, 2], [1, 1]])
# what each hands over: its own colour
values = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]])

# how well does each key fit the query?
scores = keys @ query
# divide by the root of the vector length,
weights = np.exp(scores / np.sqrt(2))
# then turn the scores into shares that add up to 1
weights = weights / weights.sum()
# a blend of the values, mostly blue
result = weights @ values
# endregion

for w, s, a in zip(words, scores, weights): print(f"{w:<6} score {s}   share {a:.2f}")
print("result:", result)
