# region vague
# "Write a function that splits a bill between friends." Three correct-looking answers.
def one(total, n): return [total / n] * n
def two(total, n): return [round(total / n, 2)] * n
def three(total, n):
    cents = round(total * 100)
    return [(cents // n + (i < cents % n)) / 100 for i in range(n)]

for f in (one, two, three):
    parts = f(100, 3)
    print(f"{f.__name__:<6}{str([round(p, 6) for p in parts]):<40} adds up to {round(sum(parts), 2)}")
# endregion
# region clear
EXAMPLES = [((100, 3), [33.34, 33.33, 33.33]), ((0, 2), [0, 0]), ((10, 4), [2.5] * 4)]      # five lines that remove the doubt
def errors_on_zero_people(f):
    try: f(10, 0); return False
    except ValueError: return True
print()
for f in (one, two, three):
    good = sum([round(x, 2) for x in f(*a)] == want and all(round(x, 2) == x for x in f(*a)) for a, want in EXAMPLES)
    try: zero = errors_on_zero_people(f)
    except ZeroDivisionError: zero = False
    print(f"{f.__name__:<6}{good} of {len(EXAMPLES)} examples   clear error for 0 people: {'yes' if zero else 'no'}")
# endregion
