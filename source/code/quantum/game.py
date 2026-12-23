"""No two people can win this game more than 75% of the time,
unless they share entangled qubits."""

from itertools import product
from sim import *

BITS = (0, 1)


# region rules
# Asha and Ravi each get a card, 0 or 1, and each answers 0 or 1.
# They win if the answers are equal. If both cards are 1, the
# answers must differ instead.
def win(card_a, card_b, a, b):
    if card_a == 1 and card_b == 1:
        return a != b
    return a == b


# A plan says what each of them answers for card 0 and for card 1.
best = 0
for a0, a1, b0, b1 in product(BITS, repeat=4):
    asha, ravi = (a0, a1), (b0, b1)
    wins = 0
    for x, y in product(BITS, repeat=2):
        wins += win(x, y, asha[x], ravi[y])
    best = max(best, wins / 4)
print(f"best possible plan without qubits:  {best:.0%}")
# endregion
# region quantum
pair = cnot(gate(start(2), H, 0), 0, 1)
# how far each turns their own qubit, for card 0 and for card 1
ASHA, RAVI = (0, 90), (45, -45)


def play(x, y):
    """The chance of each pair of answers, for cards x and y."""
    s = gate(pair, turn(-ASHA[x]), 0)
    s = gate(s, turn(-RAVI[y]), 1)
    return chances(s)


total = 0
for x, y in product(BITS, repeat=2):
    c = play(x, y)
    for a, b in product(BITS, repeat=2):
        if win(x, y, a, b):
            total += c[2 * a + b] / 4
print(f"with one entangled pair:            {total:.1%}")

# Does Ravi's card change what Asha sees? Add up her zeros.
card0, card1 = sum(play(0, 0)[:2]), sum(play(0, 1)[:2])
print(f"chance that Asha answers 0:         {card0:.0%}", end=" ")
print(f"if Ravi has card 0, {card1:.0%} if he has card 1")
# endregion
