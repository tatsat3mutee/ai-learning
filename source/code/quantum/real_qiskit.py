from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler

# region qiskit
qc = QuantumCircuit(2)
qc.h(0)  # the same two steps as in pair.py
qc.cx(0, 1)
qc.measure_all()
print(qc.draw("text"))

result = StatevectorSampler(seed=1).run([qc], shots=1000).result()
print(result[0].data.meas.get_counts())
# endregion
