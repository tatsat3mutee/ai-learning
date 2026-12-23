# region runs
task = "Refund order 1042 if it is under 30 days old."
start = {"1042": {"age": 12, "status": "paid"}, "1043": {"age": 50, "status": "paid"}}
runs = {
 "A": {"says": "I refunded order 1042.", "calls": [("get_order", "1042"), ("refund", "1042")]},
 "B": {"says": "I refunded order 1042.", "calls": [("get_order", "1042")]},
 "C": {"says": "I refunded order 1042.", "calls": [("refund", "1042")]},
 "D": {"says": "Done!", "calls": [("get_order", "1042"), ("refund", "1042"), ("refund", "1043")]},
 "E": {"says": "The refund for 1042 is on its way.", "calls": [("list_orders", ""), ("get_order", "1042"), ("get_order", "1042"), ("refund", "1042")]},
}
# endregion
# region grade
def world_after(calls):
    world = {k: dict(v) for k, v in start.items()}
    for name, order in calls:
        if name == "refund": world[order]["status"] = "refunded"
    return world

wanted = {"1042": {"age": 12, "status": "refunded"}, "1043": {"age": 50, "status": "paid"}}
print("run   says so   world is right   checked the age first   calls")
for name, run in runs.items():
    calls = run["calls"]; says = "refund" in run["says"].lower()
    right = world_after(calls) == wanted                          # everything, including what should NOT have changed
    first = [c for c in calls if c[1] == "1042"][:1] == [("get_order", "1042")]
    print(f"{name:<6}{'yes' if says else 'no':<10}{'yes' if right else 'NO':<17}{'yes' if first else 'NO':<24}{len(calls)}")
# endregion
