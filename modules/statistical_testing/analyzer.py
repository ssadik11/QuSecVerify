"""
Statistical Assertion Testing Module
Implements ancilla-based assertions and chi-square hypothesis testing.
"""

import time
from typing import Dict, Any, List, Optional, Tuple
import numpy as np
from scipy import stats
from qiskit import QuantumCircuit, execute, QuantumRegister, ClassicalRegister
from qiskit.providers.aer import AerSimulator

from utils.logger import setup_logger
from modules.core.qram_translator import QRAMProgram, QRAMInstruction

logger = setup_logger(__name__)


class AncillaAssertion:
    """Represents an ancilla-based assertion."""
    
    def __init__(self, name: str, assertion_type: str, target_qubits: List[int]):
        self.name = name
        self.type = assertion_type  # 'entanglement', 'correlation', 'superposition'
        self.target_qubits = target_qubits
    
    def add_to_circuit(self, circuit: QuantumCircuit, ancilla_qubit: int):
        """Add assertion check to circuit using ancilla qubit."""
        if self.type == 'entanglement':
            self._add_entanglement_check(circuit, ancilla_qubit)
        elif self.type == 'correlation':
            self._add_correlation_check(circuit, ancilla_qubit)
        elif self.type == 'superposition':
            self._add_superposition_check(circuit, ancilla_qubit)
    
    def _add_entanglement_check(self, circuit: QuantumCircuit, ancilla: int):
        """Check for entanglement between target qubits."""
        if len(self.target_qubits) >= 2:
            q1, q2 = self.target_qubits[0], self.target_qubits[1]
            # CNOT between ancilla and both target qubits (simplified)
            circuit.cx(q1, ancilla)
            circuit.cx(q2, ancilla)
    
    def _add_correlation_check(self, circuit: QuantumCircuit, ancilla: int):
        """Check for correlations."""
        for qubit in self.target_qubits:
            circuit.cx(qubit, ancilla)
    
    def _add_superposition_check(self, circuit: QuantumCircuit, ancilla: int):
        """Check for superposition state."""
        for qubit in self.target_qubits:
            circuit.h(qubit)
            circuit.cx(qubit, ancilla)


class StatisticalTest:
    """Statistical test definition."""
    
    def __init__(self, name: str, expected_distribution: Dict[str, float]):
        self.name = name
        self.expected_distribution = expected_distribution
    
    def run_chi_square(self,
                      observed_counts: Dict[str, int],
                      total_shots: int,
                      alpha: float = 0.05) -> Dict[str, Any]:
        """
        Run chi-square test on observed vs expected distributions.
        
        Returns:
            Test results including statistic, p-value, and decision
        """
        # Extract observed and expected frequencies
        outcomes = list(self.expected_distribution.keys())
        observed = np.array([observed_counts.get(outcome, 0) for outcome in outcomes])
        expected = np.array([self.expected_distribution[outcome] * total_shots for outcome in outcomes])
        
        # Avoid division by zero
        expected = np.where(expected == 0, 1, expected)
        
        # Chi-square statistic
        chi2_stat = np.sum((observed - expected) ** 2 / expected)
        
        # Degrees of freedom
        df = len(outcomes) - 1
        
        # P-value
        p_value = 1 - stats.chi2.cdf(chi2_stat, df)
        
        # Decision
        reject_null = p_value < alpha
        
        return {
            'test': self.name,
            'chi_square_statistic': float(chi2_stat),
            'p_value': float(p_value),
            'degrees_of_freedom': df,
            'alpha': alpha,
            'reject_null_hypothesis': reject_null,
            'interpretation': 'FAIL - distributions differ significantly' if reject_null else 'PASS - distributions match'
        }


class StatisticalAnalyzer:
    """Statistical assertion testing engine."""
    
    def __init__(self, config):
        self.config = config
        self.shots = config.get('statistical.shots', 10000)
        self.alpha = config.get('statistical.significance_level', 0.05)
        self.backend_name = config.get('statistical.backend', 'aer_simulator')
        self.enable_ancilla = config.get('statistical.enable_ancilla_assertions', True)
        
        # Initialize backend
        self.backend = AerSimulator()
        
    def analyze(self,
               qram_program: QRAMProgram,
               spec_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Run statistical assertion testing on a QRAM program.
        
        Args:
            qram_program: Program to analyze
            spec_path: Path to specification file
            
        Returns:
            Statistical analysis results
        """
        start_time = time.time()
        logger.info("Starting statistical assertion testing...")
        
        # Parse specifications for expected distributions
        statistical_specs = self._parse_specifications(spec_path)
        
        # Convert QRAM to executable circuit
        circuit = self._qram_to_circuit(qram_program)
        
        # Add ancilla assertions if enabled
        ancilla_results = []
        if self.enable_ancilla:
            assertions = self._extract_assertions(qram_program, statistical_specs)
            ancilla_results = self._run_ancilla_assertions(circuit, assertions)
        
        # Execute circuit multiple times
        logger.info(f"Executing circuit {self.shots} times...")
        counts = self._execute_circuit(circuit, self.shots)
        
        # Run statistical tests
        test_results = []
        for spec in statistical_specs:
            if 'expected_distribution' in spec:
                test = StatisticalTest(
                    name=spec['name'],
                    expected_distribution=spec['expected_distribution']
                )
                result = test.run_chi_square(counts, self.shots, self.alpha)
                test_results.append(result)
        
        # Compile results
        passed_tests = sum(1 for r in test_results if not r['reject_null_hypothesis'])
        total_tests = len(test_results)
        
        elapsed_time = time.time() - start_time
        
        logger.info(f"Statistical testing completed: {passed_tests}/{total_tests} tests passed")
        
        return {
            'status': 'success' if passed_tests == total_tests else 'failures_detected',
            'total_tests': total_tests,
            'tests_passed': passed_tests,
            'tests_failed': total_tests - passed_tests,
            'chi_square_tests': len(test_results),
            'alpha': self.alpha,
            'shots': self.shots,
            'test_results': test_results,
            'ancilla_assertions': ancilla_results,
            'observed_counts': counts,
            'time_seconds': elapsed_time
        }
    
    def _parse_specifications(self, spec_path: Optional[str]) -> List[Dict[str, Any]]:
        """Parse specifications for expected distributions."""
        if not spec_path:
            return []
        
        import json
        from pathlib import Path
        
        if not Path(spec_path).exists():
            return []
        
        try:
            with open(spec_path, 'r') as f:
                specs = json.load(f)
            return specs.get('statistical_tests', [])
        except Exception as e:
            logger.warning(f"Failed to parse specifications: {e}")
            return []
    
    def _qram_to_circuit(self, qram_program: QRAMProgram) -> QuantumCircuit:
        """Convert QRAM program to executable quantum circuit."""
        circuit = QuantumCircuit(qram_program.num_qubits, qram_program.num_classical_bits)
        
        for instruction in qram_program.instructions:
            if instruction.type == 'gate':
                self._add_gate_to_circuit(circuit, instruction)
            elif instruction.type == 'measure':
                self._add_measurement_to_circuit(circuit, instruction)
        
        return circuit
    
    def _add_gate_to_circuit(self, circuit: QuantumCircuit, instruction: QRAMInstruction):
        """Add gate instruction to circuit."""
        gate_name = instruction.operation
        qubits = instruction.qubits
        params = instruction.parameters.get('angles', [])
        
        try:
            if gate_name == 'h' and len(qubits) > 0:
                circuit.h(qubits[0])
            elif gate_name == 'x' and len(qubits) > 0:
                circuit.x(qubits[0])
            elif gate_name == 'y' and len(qubits) > 0:
                circuit.y(qubits[0])
            elif gate_name == 'z' and len(qubits) > 0:
                circuit.z(qubits[0])
            elif gate_name == 'cx' and len(qubits) >= 2:
                circuit.cx(qubits[0], qubits[1])
            elif gate_name == 'cy' and len(qubits) >= 2:
                circuit.cy(qubits[0], qubits[1])
            elif gate_name == 'cz' and len(qubits) >= 2:
                circuit.cz(qubits[0], qubits[1])
            elif gate_name == 's' and len(qubits) > 0:
                circuit.s(qubits[0])
            elif gate_name == 't' and len(qubits) > 0:
                circuit.t(qubits[0])
            elif gate_name in ['rx', 'ry', 'rz'] and len(qubits) > 0 and params:
                angle = params[0]
                if gate_name == 'rx':
                    circuit.rx(angle, qubits[0])
                elif gate_name == 'ry':
                    circuit.ry(angle, qubits[0])
                elif gate_name == 'rz':
                    circuit.rz(angle, qubits[0])
        except Exception as e:
            logger.debug(f"Failed to add gate {gate_name}: {e}")
    
    def _add_measurement_to_circuit(self, circuit: QuantumCircuit, instruction: QRAMInstruction):
        """Add measurement instruction to circuit."""
        qubits = instruction.qubits
        cbits = instruction.classical_bits
        
        for i, (q, c) in enumerate(zip(qubits, cbits)):
            try:
                circuit.measure(q, c)
            except Exception as e:
                logger.debug(f"Failed to add measurement: {e}")
    
    def _extract_assertions(self,
                           qram_program: QRAMProgram,
                           specs: List[Dict[str, Any]]) -> List[AncillaAssertion]:
        """Extract ancilla-based assertions from specifications."""
        assertions = []
        
        for spec in specs:
            if spec.get('type') == 'assertion':
                assertion = AncillaAssertion(
                    name=spec['name'],
                    assertion_type=spec.get('assertion_type', 'entanglement'),
                    target_qubits=spec.get('target_qubits', [0, 1])
                )
                assertions.append(assertion)
        
        return assertions
    
    def _run_ancilla_assertions(self,
                               circuit: QuantumCircuit,
                               assertions: List[AncillaAssertion]) -> List[Dict[str, Any]]:
        """Run ancilla-based assertion checks."""
        results = []
        
        for assertion in assertions:
            # Create augmented circuit with ancilla
            ancilla_circuit = circuit.copy()
            ancilla_idx = ancilla_circuit.num_qubits
            ancilla_circuit.add_register(QuantumRegister(1, 'ancilla'))
            ancilla_circuit.add_register(ClassicalRegister(1, 'ancilla_m'))
            
            # Add assertion
            assertion.add_to_circuit(ancilla_circuit, ancilla_idx)
            
            # Measure ancilla
            ancilla_circuit.measure(ancilla_idx, ancilla_circuit.num_clbits - 1)
            
            # Execute
            counts = self._execute_circuit(ancilla_circuit, self.shots)
            
            # Check if ancilla is predominantly |0⟩ (assertion passes)
            total_measurements = sum(counts.values())
            ancilla_0_count = sum(v for k, v in counts.items() if k[-1] == '0')
            success_rate = ancilla_0_count / total_measurements if total_measurements > 0 else 0
            
            results.append({
                'assertion': assertion.name,
                'type': assertion.type,
                'success_rate': success_rate,
                'passed': success_rate > 0.95  # 95% threshold
            })
        
        return results
    
    def _execute_circuit(self, circuit: QuantumCircuit, shots: int) -> Dict[str, int]:
        """Execute circuit and return counts."""
        try:
            # Add measurements if not present
            temp_circuit = circuit.copy()
            if temp_circuit.num_clbits == 0:
                temp_circuit.add_register(ClassicalRegister(temp_circuit.num_qubits))
                temp_circuit.measure_all()
            
            job = execute(temp_circuit, self.backend, shots=shots)
            result = job.result()
            counts = result.get_counts()
            return counts
        except Exception as e:
            logger.error(f"Circuit execution failed: {e}")
            return {}
