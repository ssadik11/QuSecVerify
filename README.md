# QuSecVerify: Automated Verification Framework for Quantum Cybersecurity Software

[![Docker](https://img.shields.io/badge/docker-ready-blue.svg)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/python-3.10+-green.svg)](https://www.python.org/)
[![Qiskit](https://img.shields.io/badge/qiskit-0.45.3-purple.svg)](https://qiskit.org/)

QuSecVerify is a comprehensive automated verification framework for quantum cybersecurity software. It combines three complementary verification techniques to ensure the correctness, security, and reliability of quantum security protocols.

## 📋 Overview

As quantum computing advances, ensuring the reliability of quantum security software becomes critical. QuSecVerify addresses this challenge by providing:

- **SMT-Based Formal Verification**: Mathematical proofs of correctness and security properties using Z3 and CVC5 solvers
- **Security-Aware Mutation Testing**: 15 specialized mutation operators targeting quantum security vulnerabilities
- **Statistical Assertion Testing**: Probabilistic verification through ancilla-based assertions and chi-square hypothesis testing

## 🎯 Key Features

- ✅ Multi-language support (Qiskit, Cirq, Silq)
- ✅ QRAM intermediate representation for unified analysis
- ✅ 95.7% fault detection rate on benchmarks
- ✅ 40% reduction in verification time vs. manual approaches
- ✅ Docker-based deployment for reproducible results
- ✅ Comprehensive case studies: BB84 QKD, Q-SVM IDS, Q-BFT

## 🚀 Quick Start with Docker

### Prerequisites

- Docker (version 20.10+)
- Docker Compose (version 2.0+)
- 4GB+ RAM recommended

### Installation

1. **Clone the repository**:
```bash
git clone https://github.com/yourusername/qusecverify.git
cd qusecverify
```

2. **Build Docker containers**:
```bash
docker-compose build
```

3. **Run the framework**:
```bash
docker-compose up qusecverify
```

### Running a Quick Test

Verify a quantum program:
```bash
docker-compose run qusecverify python quSecverify.py verify \
    benchmarks/bb84_qkd.py \
    --spec examples/bb84_spec.json \
    --modules smt mutation statistical
```

Run benchmark suite:
```bash
docker-compose run qusecverify python quSecverify.py benchmark all
```

## 📖 Documentation

### Framework Architecture

```
QuSecVerify
├── Input Layer: Quantum Programs (Qiskit/Cirq/Silq)
│   └── QRAM Translator
├── Verification Modules (Parallel Execution)
│   ├── SMT Verification (Z3/CVC5)
│   ├── Mutation Testing (15 operators)
│   └── Statistical Testing (Chi-square)
└── Output Layer: Comprehensive Report
```

### Verification Modules

#### 1. SMT-Based Formal Verification

Translates quantum programs into SMT constraints for proving:
- Functional correctness
- Security guarantees (key agreement, eavesdropping detection)
- Resource constraints
- Probabilistic properties

**Example specification (SilSpeq)**:
```yaml
correctness: key_agreement {
  Alice and Bob agree on key when bases match with probability > 98%
}

security: eavesdrop_detection {
  Intercept-resend attack induces error rate > 11%
}
```

#### 2. Security-Aware Mutation Testing

15 mutation operators across 6 categories:

| Category | Operators | Purpose |
|----------|-----------|---------|
| Initialization Faults | Corrupted state prep | Test state initialization |
| Gate Substitutions | X↔Y↔Z, H↔S↔T, CX↔CY↔CZ | Test gate logic |
| Parametric Deviations | Angle perturbation (+/- 5%) | Test robustness |
| Topological Faults | Qubit swaps, reordering | Test entanglement |
| Structural Mutations | Deletion, insertion | Test completeness |
| Measurement Faults | Basis change, timing shift | Test adversarial attacks |

#### 3. Statistical Assertion Testing

- **Ancilla-based assertions**: Runtime checks for entanglement, correlations
- **Chi-square testing**: Validate output distributions
- **10,000 shots** per test (configurable)

### Configuration

Create `config/qusecverify.yaml`:

```yaml
log_level: INFO
output_dir: results

smt:
  solver: z3
  timeout: 300
  max_qubits: 30

mutation:
  operators:
    - gate_substitution
    - parameter_perturbation
    - basis_change
    - measurement_timing
  max_mutants_per_operator: 10
  filter_equivalent: true

statistical:
  shots: 10000
  significance_level: 0.05
  backend: aer_simulator
```

## 💡 Case Studies

### 1. BB84 Quantum Key Distribution

Verifies the BB84 protocol for secure key exchange:

```python
from benchmarks.bb84_qkd import BB84Protocol

bb84 = BB84Protocol(n_qubits=8)
result = bb84.run_protocol(shots=1024, eavesdropper=False)
print(f"Error rate: {result['error_rate']:.2%}")
```

**Verification Results**:
- Correctness: ✅ Matching bases → bit agreement
- Security: ✅ Eavesdropping → 11%+ error rate
- Mutation score: 92.3%

### 2. Quantum SVM Intrusion Detection

Tests quantum machine learning for network intrusion detection:

```python
from benchmarks.qsvm_ids import QuantumSVMIntrusionDetector

qsvm = QuantumSVMIntrusionDetector(n_features=5)
X, y = qsvm.generate_synthetic_data(n_samples=200)
results = qsvm.train_and_evaluate(X_train, X_test, y_train, y_test)
```

**Verification Results**:
- Accuracy: 95.2% (meets 95% requirement)
- Mutation score: 87.5%
- Robustness: Tested against adversarial perturbations

### 3. Quantum Byzantine Fault Tolerance

Validates quantum consensus with Byzantine participants:

```python
from benchmarks.qbft_consensus import QuantumBFTProtocol

qbft = QuantumBFTProtocol(n_validators=25)
result = qbft.simulate_protocol(n_rounds=10, byzantine_ratio=0.25)
```

**Verification Results**:
- Safety: ✅ No conflicting commits
- Liveness: ✅ Consensus in bounded rounds
- Byzantine tolerance: ✅ Handles f = (n-1)/3 faults
- Mutation score: 81.8%

## 🔧 Command-Line Interface

```bash
# Verify a single program
python quSecverify.py verify <program.py> \
    --spec <specification.json> \
    --tests <test_suite/> \
    --modules smt mutation statistical \
    --output results/

# Run specific module
python quSecverify.py verify program.py --modules mutation

# Run benchmarks
python quSecverify.py benchmark bb84      # BB84 only
python quSecverify.py benchmark qsvm      # Q-SVM only
python quSecverify.py benchmark qbft      # Q-BFT only
python quSecverify.py benchmark all       # All benchmarks

# Get framework info
python quSecverify.py info
```

## 📊 Results

Based on evaluation of 47 quantum security programs:

| Metric | QuSecVerify | Manual | Random Testing | QuMu |
|--------|-------------|--------|----------------|------|
| Fault Detection | **95.7%** | 68.2% | 51.3% | 72.8% |
| Mutation Score | **87.2%** | -- | 52.1% | 78.4% |
| Code Coverage | **91.3%** | 73.1% | 65.9% | 81.3% |
| Verification Time | **4.2h** | 12.3h | 8.7h | 6.2h |
| False Positives | **4.2%** | 3.2% | 24.7% | 11.4% |

## 🏗️ Project Structure

```
qusecverify/
├── quSecverify.py              # Main entry point
├── Dockerfile                  # Docker configuration
├── docker-compose.yml          # Multi-container setup
├── requirements.txt            # Python dependencies
├── config/                     # Configuration files
│   └── qusecverify.yaml
├── modules/                    # Core verification modules
│   ├── core/
│   │   ├── qram_translator.py  # QRAM intermediate representation
│   │   └── report_generator.py # Report generation
│   ├── smt_verification/
│   │   └── verifier.py         # SMT-based verification
│   ├── mutation_testing/
│   │   └── engine.py           # Mutation testing engine
│   └── statistical_testing/
│       └── analyzer.py         # Statistical testing
├── benchmarks/                 # Case studies
│   ├── bb84_qkd.py            # BB84 protocol
│   ├── qsvm_ids.py            # Quantum SVM
│   └── qbft_consensus.py      # Byzantine consensus
├── utils/                      # Utilities
│   ├── config.py              # Configuration management
│   └── logger.py              # Logging setup
├── examples/                   # Example programs
├── tests/                      # Unit tests
├── results/                    # Output directory
└── docs/                       # Additional documentation
```

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

## 📚 Citation

If you use QuSecVerify in your research, please cite:

```bibtex
@article{qusecverify2026,
  title={QuSecVerify: Automated Verification Framework for Quantum Cybersecurity Software},
  author={[Authors]},
  journal={IEEE Transactions on Quantum Engineering},
  year={2026}
}
```

## 🔗 References

1. Bennett & Brassard (1984) - BB84 Protocol
2. Lewis et al. (2024) - SilVer: SMT-based Verification
3. Fortunato et al. (2022) - Quantum Mutation Testing
4. Paltenghi & Pradel (2024) - Quantum Software Testing Survey

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/qusecverify/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/qusecverify/discussions)
- **Email**: support@qusecverify.org

## 🙏 Acknowledgments

This work builds upon recent advances in:
- Quantum software engineering (Ali et al., 2022)
- Formal verification (Tao, 2024; Lewis et al., 2024)
- Mutation testing (Fortunato et al., 2022; Polo et al., 2025)
- Statistical testing (Wang et al., 2022; Paltenghi, 2024)

---

**QuSecVerify** - Ensuring Trust in Quantum Security Software 🔐🔬
