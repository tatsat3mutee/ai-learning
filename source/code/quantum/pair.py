from sim import *

# region pair
pair = cnot(gate(start(2), H, 0), 0, 1)
print("amplitudes of 00 01 10 11: ", [round(a, 2) for a in pair])
print("measured 1000 times:       ", measure(pair, 1000))
separate = gate(gate(start(2), H, 0), H, 1)
print("two separate qubits:       ", measure(separate, 1000))
# endregion
