"""
Example: Verifying a simple quantum program with QuSecVerify
"""

from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister

def create_bell_state():
    """Create a Bell state (maximally entangled state)."""
    qr = QuantumRegister(2, 'q')
    cr = ClassicalRegister(2, 'c')
    circuit = QuantumCircuit(qr, cr)
    
    # Create Bell state: (|00⟩ + |11⟩) / √2
    circuit.h(qr[0])
    circuit.cx(qr[0], qr[1])
    
    # Measure
    circuit.measure(qr, cr)
    
    return circuit

if __name__ == '__main__':
    circuit = create_bell_state()
    print("Bell State Circuit:")
    print(circuit)
    
    # To verify this with QuSecVerify:
    # python quSecverify.py verify examples/simple_entanglement.py \
    #     --spec examples/entanglement_spec.json \
    #     --modules statistical
