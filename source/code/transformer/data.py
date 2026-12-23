"""Little puzzles where the answer is in the text, and you have to look back to find it."""
import random
import numpy as np

THINGS = ["key", "door", "cup", "book", "lamp", "coat"]
COLOURS = ["red", "blue", "green", "black", "white", "pink"]
VOCAB = THINGS + COLOURS
ID = {w: i for i, w in enumerate(VOCAB)}

# region puzzle
def puzzle(r):
    """key red  door blue  cup green  door ___   ->   blue"""
    things, colours = r.sample(THINGS, 3), r.sample(COLOURS, 3)
    words = []
    for t, c in zip(things, colours):
        words += [t, c]
    asked = r.randrange(3)
    return words + [things[asked]], colours[asked]
# endregion

def dataset(n, seed, skip=frozenset()):
    r, out = random.Random(seed), []
    while len(out) < n:
        words, answer = puzzle(r)
        if " ".join(words) not in skip: out.append((words, answer))
    return out

def arrays(data):
    return np.array([[ID[w] for w in ws] for ws, _ in data]), np.array([ID[a] for _, a in data])
