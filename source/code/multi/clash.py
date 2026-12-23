# region clash
code = {"total": "def total(items): return sum(items)"}
def helper_a(c): return {**c, "total": "def total(items): return sum(i['price'] for i in items)"}      # decided: items are dicts
def helper_b(c): return {**c, "test": "assert total([10, 20]) == 30"}                                   # decided: items are numbers

def works(c):
    try: scope = {}; exec(c["total"], scope); exec(c["test"], scope); return "passes"
    except Exception as e: return f"fails: {type(e).__name__}: {e}"

start = dict(code)
together = {**helper_a(start), "test": helper_b(start)["test"]}                                        # both worked from the same start
print("two helpers at once:       ", works(together))
def helper_b_after(c): return {**c, "test": "assert total([{'price': 10}, {'price': 20}]) == 30"}      # sees what A decided
print("one after the other:       ", works(helper_b_after(helper_a(start))))
# endregion
