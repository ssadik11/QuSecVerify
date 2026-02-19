"""
Benchmark runner for QuSecVerify case studies.
"""

import sys
import json
from pathlib import Path
from typing import Dict, Any

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from benchmarks.bb84_qkd import BB84Protocol
from benchmarks.qsvm_ids import QuantumSVMIntrusionDetector
from benchmarks.qbft_consensus import QuantumBFTProtocol
from sklearn.model_selection import train_test_split


def run_bb84_benchmark() -> Dict[str, Any]:
    """Run BB84 QKD benchmark."""
    print("\n" + "="*60)
    print("Running BB84 Quantum Key Distribution Benchmark")
    print("="*60)
    
    bb84 = BB84Protocol(n_qubits=16)
    
    results = {
        'benchmark': 'BB84_QKD',
        'honest': bb84.run_protocol(shots=1024, eavesdropper=False),
        'with_eavesdropper': bb84.run_protocol(shots=1024, eavesdropper=True)
    }
    
    print(f"\nResults:")
    print(f"  Honest - Error Rate: {results['honest']['error_rate']:.2%}")
    print(f"  With Eve - Error Rate: {results['with_eavesdropper']['error_rate']:.2%}")
    
    # Remove non-serializable circuit objects
    results['honest'].pop('circuit', None)
    results['with_eavesdropper'].pop('circuit', None)
    
    return results


def run_qsvm_benchmark() -> Dict[str, Any]:
    """Run Quantum SVM IDS benchmark."""
    print("\n" + "="*60)
    print("Running Quantum SVM Intrusion Detection Benchmark")
    print("="*60)
    
    qsvm = QuantumSVMIntrusionDetector(n_features=5, n_qubits=5)
    
    # Generate data
    X, y = qsvm.generate_synthetic_data(n_samples=300)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42, stratify=y
    )
    
    # Train and evaluate
    eval_results = qsvm.train_and_evaluate(X_train, X_test, y_train, y_test)
    
    results = {
        'benchmark': 'QSVM_IDS',
        'dataset_size': len(X),
        'train_size': len(X_train),
        'test_size': len(X_test),
        'results': eval_results
    }
    
    print(f"\nResults:")
    print(f"  Test Accuracy: {eval_results['test_accuracy']:.2%}")
    print(f"  Precision: {eval_results['precision']:.2%}")
    print(f"  Recall: {eval_results['recall']:.2%}")
    print(f"  F1 Score: {eval_results['f1_score']:.2%}")
    
    return results


def run_qbft_benchmark() -> Dict[str, Any]:
    """Run Quantum BFT consensus benchmark."""
    print("\n" + "="*60)
    print("Running Quantum BFT Consensus Benchmark")
    print("="*60)
    
    results = {
        'benchmark': 'QBFT_Consensus',
        'configurations': []
    }
    
    for n_validators in [7, 13, 25]:
        qbft = QuantumBFTProtocol(n_validators=n_validators)
        
        # Run simulation
        sim_result = qbft.simulate_protocol(n_rounds=10, byzantine_ratio=0.25)
        
        # Remove non-serializable objects
        for round_result in sim_result.get('rounds', []):
            round_result.pop('circuit', None)
        
        results['configurations'].append(sim_result)
        
        print(f"\n  {n_validators} validators:")
        print(f"    Consensus Rate: {sim_result['consensus_success_rate']:.2%}")
        print(f"    Avg Agreement: {sim_result['average_honest_agreement']:.2%}")
    
    return results


def run_benchmark(benchmark_name: str, output_dir: str = None) -> Dict[str, Any]:
    """
    Run specified benchmark.
    
    Args:
        benchmark_name: Name of benchmark ('bb84', 'qsvm', 'qbft', 'all')
        output_dir: Directory to save results
        
    Returns:
        Benchmark results
    """
    if output_dir:
        Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    results = {}
    
    if benchmark_name in ['bb84', 'all']:
        try:
            results['bb84'] = run_bb84_benchmark()
        except Exception as e:
            print(f"Error running BB84 benchmark: {e}")
            results['bb84'] = {'error': str(e)}
    
    if benchmark_name in ['qsvm', 'all']:
        try:
            results['qsvm'] = run_qsvm_benchmark()
        except Exception as e:
            print(f"Error running QSVM benchmark: {e}")
            results['qsvm'] = {'error': str(e)}
    
    if benchmark_name in ['qbft', 'all']:
        try:
            results['qbft'] = run_qbft_benchmark()
        except Exception as e:
            print(f"Error running QBFT benchmark: {e}")
            results['qbft'] = {'error': str(e)}
    
    # Save results
    if output_dir:
        output_path = Path(output_dir) / f'benchmark_{benchmark_name}_results.json'
        with open(output_path, 'w') as f:
            json.dump(results, f, indent=2)
        print(f"\n\nResults saved to: {output_path}")
    
    return results


if __name__ == '__main__':
    import sys
    
    benchmark = 'all' if len(sys.argv) < 2 else sys.argv[1]
    output_dir = 'results' if len(sys.argv) < 3 else sys.argv[2]
    
    print("="*60)
    print("QuSecVerify Benchmark Suite")
    print("="*60)
    
    results = run_benchmark(benchmark, output_dir)
    
    print("\n" + "="*60)
    print("Benchmark Suite Complete")
    print("="*60)
