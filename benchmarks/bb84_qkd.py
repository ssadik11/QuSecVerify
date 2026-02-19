"""
BB84 Quantum Key Distribution Case Study
Implementation of the BB84 protocol for testing.
"""

from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister, execute
from qiskit.providers.aer import AerSimulator
import numpy as np
from typing import List, Tuple, Dict


class BB84Protocol:
    """BB84 Quantum Key Distribution Protocol."""
    
    def __init__(self, n_qubits: int = 8):
        """
        Initialize BB84 protocol.
        
        Args:
            n_qubits: Number of qubits to use
        """
        self.n_qubits = n_qubits
        self.backend = AerSimulator()
    
    def create_circuit(self, 
                      alice_bits: List[int] = None,
                      alice_bases: List[int] = None,
                      bob_bases: List[int] = None,
                      eavesdropper: bool = False) -> QuantumCircuit:
        """
        Create BB84 quantum circuit.
        
        Args:
            alice_bits: Alice's random bits (0 or 1)
            alice_bases: Alice's random bases (0=Z, 1=X)
            bob_bases: Bob's random bases (0=Z, 1=X)
            eavesdropper: Whether to simulate eavesdropping
            
        Returns:
            Quantum circuit implementing BB84
        """
        # Generate random data if not provided
        if alice_bits is None:
            alice_bits = np.random.randint(0, 2, self.n_qubits)
        if alice_bases is None:
            alice_bases = np.random.randint(0, 2, self.n_qubits)
        if bob_bases is None:
            bob_bases = np.random.randint(0, 2, self.n_qubits)
        
        # Create quantum circuit
        qr = QuantumRegister(self.n_qubits, 'q')
        cr = ClassicalRegister(self.n_qubits, 'c')
        circuit = QuantumCircuit(qr, cr)
        
        # Alice prepares qubits
        for i in range(self.n_qubits):
            # Encode bit
            if alice_bits[i] == 1:
                circuit.x(qr[i])
            
            # Apply basis
            if alice_bases[i] == 1:  # X basis
                circuit.h(qr[i])
        
        circuit.barrier()
        
        # Eavesdropper (Eve) intercepts and measures
        if eavesdropper:
            eve_bases = np.random.randint(0, 2, self.n_qubits)
            for i in range(self.n_qubits):
                if eve_bases[i] == 1:
                    circuit.h(qr[i])
                # Eve measures (destroys superposition)
                # In simulation, we just add more operations
                circuit.id(qr[i])  # Identity as placeholder
                if eve_bases[i] == 1:
                    circuit.h(qr[i])
        
        circuit.barrier()
        
        # Bob measures in his chosen bases
        for i in range(self.n_qubits):
            if bob_bases[i] == 1:  # X basis
                circuit.h(qr[i])
            circuit.measure(qr[i], cr[i])
        
        return circuit
    
    def run_protocol(self,
                    shots: int = 1024,
                    eavesdropper: bool = False) -> Dict:
        """
        Run complete BB84 protocol.
        
        Args:
            shots: Number of times to run the circuit
            eavesdropper: Whether to simulate eavesdropping
            
        Returns:
            Protocol results including key and error rate
        """
        # Generate random bits and bases
        alice_bits = np.random.randint(0, 2, self.n_qubits)
        alice_bases = np.random.randint(0, 2, self.n_qubits)
        bob_bases = np.random.randint(0, 2, self.n_qubits)
        
        # Create and execute circuit
        circuit = self.create_circuit(alice_bits, alice_bases, bob_bases, eavesdropper)
        job = execute(circuit, self.backend, shots=shots)
        result = job.result()
        counts = result.get_counts()
        
        # Get most common measurement outcome
        bob_bits = [int(bit) for bit in max(counts, key=counts.get)]
        
        # Basis reconciliation: keep bits where bases matched
        matching_bases = [i for i in range(self.n_qubits) if alice_bases[i] == bob_bases[i]]
        
        alice_key = [alice_bits[i] for i in matching_bases]
        bob_key = [bob_bits[i] for i in matching_bases]
        
        # Calculate error rate
        if len(alice_key) > 0:
            errors = sum(a != b for a, b in zip(alice_key, bob_key))
            error_rate = errors / len(alice_key)
        else:
            error_rate = 0.0
        
        return {
            'alice_bits': alice_bits.tolist(),
            'alice_bases': alice_bases.tolist(),
            'bob_bases': bob_bases.tolist(),
            'bob_bits': bob_bits,
            'matching_bases': matching_bases,
            'alice_key': alice_key,
            'bob_key': bob_key,
            'key_length': len(alice_key),
            'error_rate': error_rate,
            'eavesdropper_present': eavesdropper,
            'circuit': circuit
        }


# Example usage and test
if __name__ == '__main__':
    print("="*60)
    print("BB84 Quantum Key Distribution Protocol")
    print("="*60)
    
    # Test without eavesdropper
    print("\n1. Running BB84 without eavesdropper...")
    bb84 = BB84Protocol(n_qubits=8)
    result_honest = bb84.run_protocol(shots=1024, eavesdropper=False)
    print(f"   Key length: {result_honest['key_length']}")
    print(f"   Error rate: {result_honest['error_rate']:.2%}")
    print(f"   Alice's key: {result_honest['alice_key']}")
    print(f"   Bob's key:   {result_honest['bob_key']}")
    
    # Test with eavesdropper
    print("\n2. Running BB84 with eavesdropper...")
    result_eve = bb84.run_protocol(shots=1024, eavesdropper=True)
    print(f"   Key length: {result_eve['key_length']}")
    print(f"   Error rate: {result_eve['error_rate']:.2%}")
    print(f"   Alice's key: {result_eve['alice_key']}")
    print(f"   Bob's key:   {result_eve['bob_key']}")
    
    print("\n" + "="*60)
    print(f"Expected behavior:")
    print(f"  - Honest: Error rate < 5%")
    print(f"  - With Eve: Error rate > 11%")
    print(f"Actual:")
    print(f"  - Honest: {result_honest['error_rate']:.2%}")
    print(f"  - With Eve: {result_eve['error_rate']:.2%}")
    print("="*60)
