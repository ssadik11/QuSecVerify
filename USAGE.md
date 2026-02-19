# QuSecVerify Usage Guide

## Table of Contents

1. [Installation](#installation)
2. [Basic Usage](#basic-usage)
3. [Advanced Features](#advanced-features)
4. [Case Studies](#case-studies)
5. [Troubleshooting](#troubleshooting)

## Installation

### Using Docker (Recommended)

```bash
# Clone repository
git clone https://github.com/yourusername/qusecverify.git
cd qusecverify

# Build and run
docker-compose build
docker-compose up
```

### Local Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Verify installation
python quSecverify.py info
```

## Basic Usage

### 1. Verify a Quantum Program

```bash
python quSecverify.py verify <program.py> \
    --spec <specification.json> \
    --modules smt mutation statistical
```

**Example:**
```bash
python quSecverify.py verify benchmarks/bb84_qkd.py \
    --spec examples/bb84_spec.json \
    --modules smt mutation statistical \
    --output results/bb84
```

### 2. Run Specific Module

**SMT Verification Only:**
```bash
python quSecverify.py verify program.py --modules smt
```

**Mutation Testing Only:**
```bash
python quSecverify.py verify program.py --modules mutation --tests test_suite/
```

**Statistical Testing Only:**
```bash
python quSecverify.py verify program.py --modules statistical
```

### 3. Run Benchmarks

```bash
# All benchmarks
python quSecverify.py benchmark all

# Specific benchmark
python quSecverify.py benchmark bb84
python quSecverify.py benchmark qsvm
python quSecverify.py benchmark qbft
```

## Advanced Features

### Custom Configuration

Create `my_config.yaml`:

```yaml
log_level: DEBUG
output_dir: my_results

smt:
  solver: cvc5
  timeout: 600
  max_qubits: 50

mutation:
  operators:
    - gate_substitution
    - measurement_timing
  max_mutants_per_operator: 20

statistical:
  shots: 50000
  significance_level: 0.01
```

Use with:
```bash
python quSecverify.py verify program.py --config my_config.yaml
```

### Writing Specifications

Example `specification.json`:

```json
{
  "properties": [
    {
      "name": "correctness",
      "type": "functional",
      "description": "Output matches expected behavior"
    },
    {
      "name": "security",
      "type": "security",
      "description": "Adversarial attacks are detectable"
    }
  ],
  "statistical_tests": [
    {
      "name": "output_distribution",
      "type": "chi_square",
      "expected_distribution": {
        "00": 0.5,
        "11": 0.5
      }
    }
  ]
}
```

### Creating Test Suites

Example `test_suite.json`:

```json
[
  {
    "name": "test_honest_scenario",
    "input": {
      "n_qubits": 8,
      "eavesdropper": false
    },
    "expected": {
      "error_rate": {"max": 0.05}
    }
  },
  {
    "name": "test_with_eavesdropper",
    "input": {
      "n_qubits": 8,
      "eavesdropper": true
    },
    "expected": {
      "error_rate": {"min": 0.11}
    }
  }
]
```

## Case Studies

### BB84 Quantum Key Distribution

```python
from benchmarks.bb84_qkd import BB84Protocol

# Initialize protocol
bb84 = BB84Protocol(n_qubits=16)

# Run without eavesdropper
result_honest = bb84.run_protocol(shots=1024, eavesdropper=False)
print(f"Honest error rate: {result_honest['error_rate']:.2%}")

# Run with eavesdropper
result_eve = bb84.run_protocol(shots=1024, eavesdropper=True)
print(f"Eve error rate: {result_eve['error_rate']:.2%}")

# Verify with framework
# python quSecverify.py verify benchmarks/bb84_qkd.py
```

### Quantum SVM for Intrusion Detection

```python
from benchmarks.qsvm_ids import QuantumSVMIntrusionDetector
from sklearn.model_selection import train_test_split

# Initialize detector
qsvm = QuantumSVMIntrusionDetector(n_features=5, n_qubits=5)

# Generate training data
X, y = qsvm.generate_synthetic_data(n_samples=300)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.3)

# Train and evaluate
results = qsvm.train_and_evaluate(X_train, X_test, y_train, y_test)
print(f"Accuracy: {results['test_accuracy']:.2%}")
```

### Quantum Byzantine Fault Tolerance

```python
from benchmarks.qbft_consensus import QuantumBFTProtocol

# Initialize protocol
qbft = QuantumBFTProtocol(n_validators=25)

# Run simulation
results = qbft.simulate_protocol(
    n_rounds=10,
    byzantine_ratio=0.25
)

print(f"Consensus rate: {results['consensus_success_rate']:.2%}")
print(f"Byzantine tolerance: {results['byzantine_tolerance']} nodes")
```

## Troubleshooting

### Common Issues

**1. Docker build fails**
```bash
# Clean and rebuild
docker-compose down -v
docker system prune -a
docker-compose build --no-cache
```

**2. Import errors**
```bash
# Ensure you're in the correct directory
cd /path/to/qusecverify

# Install dependencies
pip install -r requirements.txt
```

**3. SMT solver timeout**
```yaml
# Increase timeout in config
smt:
  timeout: 1200  # 20 minutes
  max_qubits: 20  # Reduce if needed
```

**4. Out of memory**
```yaml
# Reduce shots for statistical testing
statistical:
  shots: 1000  # Instead of 10000
```

### Getting Help

- Check logs: `docker-compose logs qusecverify`
- Run tests: `pytest tests/ -v`
- Open an issue: [GitHub Issues](https://github.com/yourusername/qusecverify/issues)

## Performance Tips

1. **Parallel Execution**: Enable in config for mutation testing
2. **Equivalent Mutant Filtering**: Keep enabled to reduce runtime
3. **Adjust Shots**: Balance accuracy vs. speed for statistical tests
4. **Qubit Limits**: Set realistic `max_qubits` based on available memory

## Best Practices

1. **Start Small**: Test with small circuits before scaling up
2. **Incremental Verification**: Run modules separately first
3. **Version Control**: Track specifications and test suites
4. **Documentation**: Document expected behavior and security properties
5. **Continuous Integration**: Integrate into CI/CD pipeline

---

For more information, see the [README.md](README.md) or visit the [documentation](docs/).
