import sys; sys.path.insert(0, "retrieval")
from search import RICH, terms, rarity, with_hints
from pages import FRESH, QUESTIONS
# region decide
def covered(question):
    """What share of the question's important words does the best page contain?"""
    page = RICH[with_hints(question)[0]]; important = set(terms(question))
    total = sum(rarity(w, RICH) for w in important) or 1
    return sum(rarity(w, RICH) for w in important if w in page) / total

OUTSIDE = ["what is your chief executive called", "do you sell laptops", "who won the cricket match", "can you write my essay", "are you hiring engineers",
           "is the WX-300 waterproof", "what colour does the WX-200 come in", "can I get a student rate"]
inside = [covered(q) for q, _ in QUESTIONS + FRESH]; outside = [covered(q) for q in OUTSIDE]
print("answer if covered above   answers a real one   answers one it can't")
for line in (0, .2, .4, .6):
    print(f"{line:>12.0%}{sum(c > line for c in inside):>20} of {len(inside)}{sum(c > line for c in outside):>18} of {len(outside)}")
print()
for q in OUTSIDE[5:]: print(f"{covered(q):>4.0%}  {q}  -> {with_hints(q)[0]}")
# endregion
