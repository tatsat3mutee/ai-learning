from sim import *

# region sign
plus = gate(start(1), H, 0)
minus = gate(plus, Z, 0)
print("            amplitudes   ", end="     ")
print("measured 1000 times    after one more H")
for name, s in (("plus", plus), ("minus", minus)):
    again = gate(s, H, 0)
    print(f"{name:<8}{s[0]:+.2f}  {s[1]:+.2f}", end="      ")
    print(measure(s, 1000), " ", measure(again, 1000))
# endregion
