from search import *
from pages import FRESH
# region misses
print(f"{'place of the right page:':<52}words  meaning  hints")
for q, answer in QUESTIONS:
    place = [find(q).index(answer) + 1 for find in (by_word, by_meaning, with_hints)]
    if place[0] > 3: print(f"{q:<52}{place[0]:>5}{place[1]:>9}{place[2]:>7}")
print("\n8 fresh questions, right page first:", {name: sum(find(q)[0] == a for q, a in FRESH)
      for name, find in (("words", by_word), ("meaning", by_meaning), ("hints", with_hints))})
# endregion
