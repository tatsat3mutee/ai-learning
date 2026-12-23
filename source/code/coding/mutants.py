"""Are the tests any good? Break the code on purpose and see whether they notice."""
# region code
CODE = '''
def price(amount, member, coupon):
    if amount < 0: raise ValueError("negative")
    if member: amount = amount * 0.9
    if coupon and amount >= 500: amount = amount - 50
    return round(amount, 2)
'''
def weak_tests(price):                                           # every line of the code runs, so coverage says 100%
    assert price(1000, True, True) is not None
    assert price(100, False, False) == 100
    try: price(-1, False, False)
    except Exception: pass
def good_tests(price):
    assert price(1000, True, False) == 900
    assert price(1000, True, True) == 850
    assert price(500, False, True) == 450 and price(499, False, True) == 499
    assert price(99.99, True, False) == 89.99
    try: price(-1, False, False); assert False
    except ValueError: pass
# endregion
# region mutants
BREAKS = [("* 0.9", "* 0.8"), ("if member", "if not member"), (">= 500", "> 500"), ("- 50", "+ 50"), ("amount < 0", "amount < -99"), ("round(amount, 2)", "round(amount)"), ("coupon and", "coupon or")]
def notices(tests, code):
    scope = {}; exec(code, scope)
    try: tests(scope["price"]); return False
    except AssertionError: return True
    except Exception: return True
for name, tests in (("weak tests", weak_tests), ("good tests", good_tests)):
    assert not notices(tests, CODE)                              # both pass on the correct code
    missed = [f"{a} -> {b}" for a, b in BREAKS if not notices(tests, CODE.replace(a, b, 1))]
    print(f"{name}: caught {len(BREAKS) - len(missed)} of {len(BREAKS)} broken versions" + (f"\n   missed: {'; '.join(missed)}" if missed else ""))
# endregion
