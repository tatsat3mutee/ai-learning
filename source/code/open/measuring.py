payments = ["fraud"] * 20 + ["fine"] * 980

def report(name, says):
    right = sum(a == b for a, b in zip(payments, says)) / len(payments)
    caught = sum(a == b == "fraud" for a, b in zip(payments, says))
    alarms = sum(b == "fraud" for b in says)
    print(f"{name:<16} {right:5.1%} right   catches {caught:>2} of 20 frauds   raises {alarms} alarms")

report("always says fine", ["fine"] * 1000)
report("a real detector", ["fraud"] * 16 + ["fine"] * 4 + ["fraud"] * 34 + ["fine"] * 946)
