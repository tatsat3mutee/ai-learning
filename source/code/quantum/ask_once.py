from sim import *

# region ask
# A hidden function takes 0 or 1 and returns 0 or 1.
# Is f(0) the same as f(1)?
FUNCTIONS = {
    "always 0": lambda x: 0,
    "always 1": lambda x: 1,
    "copy": lambda x: x,
    "opposite": lambda x: 1 - x,
}


# one question: turn the sign wherever f says 1
def ask(f, state):
    return [a * (-1) ** f(x) for x, a in enumerate(state)]


for name, f in FUNCTIONS.items():
    s = gate(start(1), H, 0)
    s = ask(f, s)  # the only question
    s = gate(s, H, 0)
    answer = next(iter(measure(s, 1)))
    verdict = "same" if answer == "0" else "different"
    print(f"{name:<10} one question, measured {answer}  ->  {verdict}")
# endregion
