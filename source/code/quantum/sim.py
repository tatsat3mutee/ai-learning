"""A small quantum computer simulator, in plain Python.

A state is one number (an amplitude) for each possible answer.
"""

import math, random

S = 1 / math.sqrt(2)
H = ((S, S), (S, -S))  # Hadamard: from certain to undecided, and back
X = ((0, 1), (1, 0))  # flip
Z = ((1, 0), (0, -1))  # leave 0 alone, turn the sign of 1


def turn(degrees):
    a = math.radians(degrees) / 2
    return ((math.cos(a), -math.sin(a)), (math.sin(a), math.cos(a)))


# region sim
# everything at 000...0
def start(n):
    return [1.0] + [0.0] * (2**n - 1)


def gate(state, g, q):
    """Apply a one-qubit gate to qubit q. Qubit 0 is the leftmost digit."""
    n = len(state).bit_length() - 1
    step = 2 ** (n - 1 - q)
    out = list(state)
    for i in range(len(state)):
        if not i & step:  # i has a 0 at q, j is the same with a 1
            j = i | step
            a, b = state[i], state[j]
            out[i], out[j] = (
                g[0][0] * a + g[0][1] * b,
                g[1][0] * a + g[1][1] * b,
            )
    return out


# flip the target where the control is 1
def cnot(state, control, target):
    n = len(state).bit_length() - 1
    c, t = 2 ** (n - 1 - control), 2 ** (n - 1 - target)
    return [
        state[i ^ t] if i & c else state[i] for i in range(len(state))
    ]


# the rule: chance = amplitude squared
def chances(state):
    return [abs(a) ** 2 for a in state]


# endregion
def measure(state, times, seed=1):
    n = len(state).bit_length() - 1
    got = random.Random(seed).choices(
        range(len(state)), chances(state), k=times
    )
    return {
        format(i, f"0{n}b"): got.count(i)
        for i in range(len(state))
        if i in got
    }
