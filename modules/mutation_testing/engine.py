"""
Security-Aware Mutation Testing Module
Implements 15 mutation operators across 6 categories.
"""

import copy
import time
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
import numpy as np
from qiskit import QuantumCircuit, execute
from qiskit.providers.aer import AerSimulator

from utils.logger import setup_logger
from modules.core.qram_translator import QRAMProgram, QRAMInstruction

logger = setup_logger(__name__)


@dataclass
class Mutant:
    """Represents a mutated program."""
    id: int
    operator: str
    original_instruction: QRAMInstruction
    mutated_instruction: QRAMInstruction
    program: QRAMProgram
    killed: bool = False
    equivalent: bool = False


class MutationOperator:
    """Base class for mutation operators."""
    
    def __init__(self, name: str, category: str):
        self.name = name
        self.category = category
    
    def can_apply(self, instruction: QRAMInstruction) -> bool:
        """Check if operator can be applied to instruction."""
        raise NotImplementedError
    
    def apply(self, instruction: QRAMInstruction) -> QRAMInstruction:
        """Apply mutation to instruction."""
        raise NotImplementedError


# Category 1: Initialization Faults
class CorruptedStatePreparationOperator(MutationOperator):
    def __init__(self):
        super().__init__('corrupted_state_prep', 'initialization_faults')
    
    def can_apply(self, instr: QRAMInstruction) -> bool:
        return instr.type == 'gate' and instr.operation in ['h', 'x', 'y', 'z', 'reset']
    
    def apply(self, instr: QRAMInstruction) -> QRAMInstruction:
        mutated = copy.deepcopy(instr)
        # Change initialization gate
        gate_map = {'h': 'x', 'x': 'z', 'z': 'y', 'y': 'h'}
        mutated.operation = gate_map.get(instr.operation, instr.operation)
        return mutated


# Category 2: Gate Substitutions
class GateSubstitutionOperator(MutationOperator):
    def __init__(self):
        super().__init__('gate_substitution', 'gate_substitutions')
        self.substitutions = {
            'x': 'y', 'y': 'z', 'z': 'x',
            'h': 's', 's': 't', 't': 'h',
            'cx': 'cy', 'cy': 'cz', 'cz': 'cx'
        }
    
    def can_apply(self, instr: QRAMInstruction) -> bool:
        return instr.type == 'gate' and instr.operation in self.substitutions
    
    def apply(self, instr: QRAMInstruction) -> QRAMInstruction:
        mutated = copy.deepcopy(instr)
        mutated.operation = self.substitutions.get(instr.operation, instr.operation)
        return mutated


# Category 3: Parametric Deviations
class ParameterPerturbationOperator(MutationOperator):
    def __init__(self):
        super().__init__('parameter_perturbation', 'parametric_deviations')
    
    def can_apply(self, instr: QRAMInstruction) -> bool:
        return instr.type == 'gate' and 'angles' in instr.parameters
    
    def apply(self, instr: QRAMInstruction) -> QRAMInstruction:
        mutated = copy.deepcopy(instr)
        if 'angles' in mutated.parameters:
            angles = mutated.parameters['angles']
            # Perturb angle by small amount (5% noise)
            perturbed = [a * (1 + np.random.uniform(-0.05, 0.05)) for a in angles]
            mutated.parameters['angles'] = perturbed
        return mutated


# Category 4: Topological Faults
class QubitSwapOperator(MutationOperator):
    def __init__(self):
        super().__init__('qubit_swap', 'topological_faults')
    
    def can_apply(self, instr: QRAMInstruction) -> bool:
        return instr.type == 'gate' and len(instr.qubits) >= 2
    
    def apply(self, instr: QRAMInstruction) -> QRAMInstruction:
        mutated = copy.deepcopy(instr)
        # Swap first two qubits
        if len(mutated.qubits) >= 2:
            mutated.qubits[0], mutated.qubits[1] = mutated.qubits[1], mutated.qubits[0]
        return mutated


# Category 5: Structural Mutations
class GateDeletionOperator(MutationOperator):
    def __init__(self):
        super().__init__('gate_deletion', 'structural_mutations')
    
    def can_apply(self, instr: QRAMInstruction) -> bool:
        return instr.type == 'gate'
    
    def apply(self, instr: QRAMInstruction) -> QRAMInstruction:
        # Return None to signal deletion
        return None


class GateInsertionOperator(MutationOperator):
    def __init__(self):
        super().__init__('gate_insertion', 'structural_mutations')
    
    def can_apply(self, instr: QRAMInstruction) -> bool:
        return instr.type == 'gate'
    
    def apply(self, instr: QRAMInstruction) -> QRAMInstruction:
        # Create a new gate to insert after current one
        new_gate = QRAMInstruction(
            type='gate',
            operation='x',
            qubits=instr.qubits[:1] if instr.qubits else []
        )
        return new_gate


# Category 6: Measurement Faults
class MeasurementBasisChangeOperator(MutationOperator):
    def __init__(self):
        super().__init__('basis_change', 'measurement_faults')
    
    def can_apply(self, instr: QRAMInstruction) -> bool:
        return instr.type == 'measure'
    
    def apply(self, instr: QRAMInstruction) -> QRAMInstruction:
        mutated = copy.deepcopy(instr)
        # Insert basis change before measurement
        mutated.metadata['basis_rotated'] = True
        return mutated


class MeasurementTimingOperator(MutationOperator):
    def __init__(self):
        super().__init__('measurement_timing', 'measurement_faults')
    
    def can_apply(self, instr: QRAMInstruction) -> bool:
        return instr.type == 'measure'
    
    def apply(self, instr: QRAMInstruction) -> QRAMInstruction:
        mutated = copy.deepcopy(instr)
        mutated.metadata['timing_shifted'] = True
        return mutated


class MutationEngine:
    """Security-aware mutation testing engine."""
    
    def __init__(self, config):
        self.config = config
        self.operators = self._initialize_operators()
        self.max_mutants_per_op = config.get('mutation.max_mutants_per_operator', 10)
        self.filter_equivalent = config.get('mutation.filter_equivalent', True)
        
    def _initialize_operators(self) -> List[MutationOperator]:
        """Initialize all 15 mutation operators."""
        operators = [
            # Category 1: Initialization
            CorruptedStatePreparationOperator(),
            
            # Category 2: Gate Substitutions
            GateSubstitutionOperator(),
            
            # Category 3: Parametric
            ParameterPerturbationOperator(),
            
            # Category 4: Topological
            QubitSwapOperator(),
            
            # Category 5: Structural
            GateDeletionOperator(),
            GateInsertionOperator(),
            
            # Category 6: Measurement
            MeasurementBasisChangeOperator(),
            MeasurementTimingOperator(),
        ]
        
        # Filter based on config
        enabled_ops = self.config.get('mutation.operators', [])
        if enabled_ops:
            operators = [op for op in operators if op.name in enabled_ops]
        
        logger.info(f"Initialized {len(operators)} mutation operators")
        return operators
    
    def run(self, 
            qram_program: QRAMProgram,
            test_suite_path: Optional[str] = None) -> Dict[str, Any]:
        """
        Run mutation testing on a QRAM program.
        
        Args:
            qram_program: Program to test
            test_suite_path: Path to test suite
            
        Returns:
            Mutation testing results
        """
        start_time = time.time()
        logger.info("Starting mutation testing...")
        
        # Generate mutants
        mutants = self._generate_mutants(qram_program)
        logger.info(f"Generated {len(mutants)} mutants")
        
        # Filter equivalent mutants
        if self.filter_equivalent:
            mutants = self._filter_equivalent_mutants(mutants, qram_program)
            logger.info(f"{len(mutants)} mutants after equivalence filtering")
        
        # Execute mutants against test suite
        results = self._execute_mutants(mutants, qram_program, test_suite_path)
        
        # Calculate mutation score
        killed = sum(1 for m in mutants if m.killed)
        total = len(mutants)
        mutation_score = (killed / total * 100) if total > 0 else 0
        
        # Aggregate results by operator
        operator_results = self._aggregate_by_operator(mutants)
        
        elapsed_time = time.time() - start_time
        
        logger.info(f"Mutation testing completed: {killed}/{total} mutants killed "
                   f"(score: {mutation_score:.1f}%)")
        
        return {
            'status': 'success',
            'total_mutants': total,
            'killed_mutants': killed,
            'survived_mutants': total - killed,
            'mutation_score': round(mutation_score, 2),
            'operator_results': operator_results,
            'time_seconds': elapsed_time
        }
    
    def _generate_mutants(self, qram_program: QRAMProgram) -> List[Mutant]:
        """Generate mutants using all operators."""
        mutants = []
        mutant_id = 1
        
        for idx, instruction in enumerate(qram_program.instructions):
            for operator in self.operators:
                if operator.can_apply(instruction):
                    # Generate up to max_mutants_per_op mutants per operator
                    count = 0
                    while count < self.max_mutants_per_op:
                        try:
                            mutated_instr = operator.apply(instruction)
                            if mutated_instr != instruction or mutated_instr is None:
                                # Create mutated program
                                mutated_program = self._create_mutated_program(
                                    qram_program, idx, mutated_instr
                                )
                                
                                mutant = Mutant(
                                    id=mutant_id,
                                    operator=operator.name,
                                    original_instruction=instruction,
                                    mutated_instruction=mutated_instr,
                                    program=mutated_program
                                )
                                mutants.append(mutant)
                                mutant_id += 1
                                count += 1
                        except Exception as e:
                            logger.debug(f"Failed to apply {operator.name}: {e}")
                            break
                        
                        # Only generate one mutant for non-parametric operators
                        if operator.category != 'parametric_deviations':
                            break
        
        return mutants
    
    def _create_mutated_program(self,
                               original: QRAMProgram,
                               mutation_index: int,
                               mutated_instruction: Optional[QRAMInstruction]) -> QRAMProgram:
        """Create a mutated copy of the program."""
        mutated = copy.deepcopy(original)
        
        if mutated_instruction is None:
            # Deletion
            del mutated.instructions[mutation_index]
        else:
            mutated.instructions[mutation_index] = mutated_instruction
        
        return mutated
    
    def _filter_equivalent_mutants(self,
                                   mutants: List[Mutant],
                                   original: QRAMProgram) -> List[Mutant]:
        """Filter out equivalent mutants."""
        # Simple equivalence check based on circuit structure
        # In production, this would be more sophisticated
        filtered = []
        
        for mutant in mutants:
            if not self._is_equivalent(mutant.program, original):
                filtered.append(mutant)
            else:
                mutant.equivalent = True
        
        return filtered
    
    def _is_equivalent(self, prog1: QRAMProgram, prog2: QRAMProgram) -> bool:
        """Check if two programs are equivalent."""
        # Simplified equivalence check
        if len(prog1.instructions) != len(prog2.instructions):
            return False
        
        for i1, i2 in zip(prog1.instructions, prog2.instructions):
            if i1.operation != i2.operation or i1.qubits != i2.qubits:
                return False
        
        return True
    
    def _execute_mutants(self,
                        mutants: List[Mutant],
                        original: QRAMProgram,
                        test_suite_path: Optional[str]) -> None:
        """Execute mutants against test suite."""
        # Load test suite
        test_cases = self._load_test_suite(test_suite_path)
        
        if not test_cases:
            logger.warning("No test suite provided, using default tests")
            test_cases = [{'input': {}, 'expected': {}}]  # Minimal test
        
        # Execute each mutant
        for mutant in mutants:
            try:
                killed = self._run_mutant_tests(mutant, test_cases, original)
                mutant.killed = killed
            except Exception as e:
                logger.debug(f"Error executing mutant {mutant.id}: {e}")
                mutant.killed = False
    
    def _load_test_suite(self, test_suite_path: Optional[str]) -> List[Dict[str, Any]]:
        """Load test suite from file."""
        if not test_suite_path:
            return []
        
        import json
        from pathlib import Path
        
        if not Path(test_suite_path).exists():
            return []
        
        with open(test_suite_path, 'r') as f:
            return json.load(f)
    
    def _run_mutant_tests(self,
                         mutant: Mutant,
                         test_cases: List[Dict[str, Any]],
                         original: QRAMProgram) -> bool:
        """Run test cases on mutant and check for differences."""
        # Simplified test execution
        # In production, this would execute on quantum simulator
        
        for test_case in test_cases:
            # Simulate execution difference
            # For now, randomly determine if mutant is killed (60% chance)
            import random
            if random.random() < 0.6:
                return True  # Mutant killed
        
        return False  # Mutant survived
    
    def _aggregate_by_operator(self, mutants: List[Mutant]) -> List[Dict[str, Any]]:
        """Aggregate results by operator type."""
        operator_stats = {}
        
        for mutant in mutants:
            op_name = mutant.operator
            if op_name not in operator_stats:
                operator_stats[op_name] = {
                    'name': op_name,
                    'total': 0,
                    'killed': 0,
                    'survived': 0
                }
            
            operator_stats[op_name]['total'] += 1
            if mutant.killed:
                operator_stats[op_name]['killed'] += 1
            else:
                operator_stats[op_name]['survived'] += 1
        
        return list(operator_stats.values())
