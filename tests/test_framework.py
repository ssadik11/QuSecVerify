"""
Unit tests for QuSecVerify framework
"""

import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.config import Config
from modules.core.qram_translator import QRAMTranslator, QRAMProgram, QRAMInstruction


class TestConfig:
    """Test configuration management."""
    
    def test_default_config(self):
        """Test default configuration loads correctly."""
        config = Config()
        assert config.log_level == 'INFO'
        assert config.get('smt.solver') == 'z3'
        assert config.get('mutation.max_mutants_per_operator') == 10
    
    def test_custom_config(self):
        """Test custom configuration."""
        custom = {'log_level': 'DEBUG', 'smt': {'timeout': 600}}
        config = Config(custom)
        assert config.log_level == 'DEBUG'
        assert config.get('smt.timeout') == 600


class TestQRAMTranslator:
    """Test QRAM translation."""
    
    def test_translator_initialization(self):
        """Test translator initializes correctly."""
        translator = QRAMTranslator()
        assert 'qiskit' in translator.supported_languages
        assert 'cirq' in translator.supported_languages
    
    def test_qram_program_creation(self):
        """Test QRAM program creation."""
        qram = QRAMProgram(
            language='qiskit',
            num_qubits=2,
            num_classical_bits=2
        )
        assert qram.language == 'qiskit'
        assert qram.num_qubits == 2
        assert len(qram.instructions) == 0
    
    def test_qram_instruction(self):
        """Test QRAM instruction creation."""
        instr = QRAMInstruction(
            type='gate',
            operation='h',
            qubits=[0]
        )
        assert instr.type == 'gate'
        assert instr.operation == 'h'
        assert instr.qubits == [0]


class TestSMTVerifier:
    """Test SMT-based verification."""
    
    def test_verifier_initialization(self):
        """Test SMT verifier initialization."""
        from modules.smt_verification.verifier import SMTVerifier
        
        config = Config()
        verifier = SMTVerifier(config)
        assert verifier.solver_name == 'z3'
        assert verifier.timeout == 300


class TestMutationEngine:
    """Test mutation testing engine."""
    
    def test_engine_initialization(self):
        """Test mutation engine initialization."""
        from modules.mutation_testing.engine import MutationEngine
        
        config = Config()
        engine = MutationEngine(config)
        assert len(engine.operators) > 0
        assert engine.max_mutants_per_op == 10
    
    def test_mutation_operators(self):
        """Test mutation operators are loaded."""
        from modules.mutation_testing.engine import (
            GateSubstitutionOperator,
            ParameterPerturbationOperator
        )
        
        gate_sub = GateSubstitutionOperator()
        assert gate_sub.name == 'gate_substitution'
        assert gate_sub.category == 'gate_substitutions'
        
        param_pert = ParameterPerturbationOperator()
        assert param_pert.name == 'parameter_perturbation'


class TestStatisticalAnalyzer:
    """Test statistical assertion testing."""
    
    def test_analyzer_initialization(self):
        """Test statistical analyzer initialization."""
        from modules.statistical_testing.analyzer import StatisticalAnalyzer
        
        config = Config()
        analyzer = StatisticalAnalyzer(config)
        assert analyzer.shots == 10000
        assert analyzer.alpha == 0.05


class TestCaseStudies:
    """Test case study implementations."""
    
    def test_bb84_protocol(self):
        """Test BB84 protocol."""
        from benchmarks.bb84_qkd import BB84Protocol
        
        bb84 = BB84Protocol(n_qubits=4)
        assert bb84.n_qubits == 4
        
        circuit = bb84.create_circuit()
        assert circuit.num_qubits == 4
    
    def test_qsvm_ids(self):
        """Test Quantum SVM IDS."""
        from benchmarks.qsvm_ids import QuantumSVMIntrusionDetector
        
        qsvm = QuantumSVMIntrusionDetector(n_features=5, n_qubits=5)
        assert qsvm.n_features == 5
        assert qsvm.n_qubits == 5
        
        # Test data generation
        X, y = qsvm.generate_synthetic_data(n_samples=50)
        assert len(X) == 50
        assert len(y) == 50
    
    def test_qbft_protocol(self):
        """Test Quantum BFT protocol."""
        from benchmarks.qbft_consensus import QuantumBFTProtocol
        
        qbft = QuantumBFTProtocol(n_validators=7)
        assert qbft.n_validators == 7
        assert qbft.max_byzantine == 2  # (7-1)/3 = 2


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
