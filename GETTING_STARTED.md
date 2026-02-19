# QuSecVerify - Getting Started

Welcome to QuSecVerify! This guide will help you get up and running quickly.

## Prerequisites Check

Before starting, ensure you have:

- [ ] Docker installed (v20.10+)
- [ ] Docker Compose installed (v2.0+)
- [ ] At least 4GB RAM available
- [ ] Linux/macOS/Windows with WSL2

Verify installations:
```bash
docker --version
docker-compose --version
```

## Quick Start (5 Minutes)

### Step 1: Get the Code

```bash
# Clone repository
git clone https://github.com/yourusername/qusecverify.git
cd qusecverify
```

### Step 2: Build

```bash
# Build Docker containers
docker-compose build
```

This will take 5-10 minutes on first run.

### Step 3: Run Your First Verification

```bash
# Run BB84 quantum key distribution benchmark
docker-compose run --rm qusecverify python benchmarks/bb84_qkd.py
```

Expected output:
```
==============================================================
BB84 Quantum Key Distribution Protocol
==============================================================

1. Running BB84 without eavesdropper...
   Key length: 4
   Error rate: 0.00%
   
2. Running BB84 with eavesdropper...
   Key length: 4
   Error rate: 25.00%
==============================================================
```

### Step 4: Run Full Verification

```bash
# Verify BB84 with all three modules
make verify
```

This runs:
- ✅ SMT-based formal verification
- ✅ Security-aware mutation testing
- ✅ Statistical assertion testing

### Step 5: View Results

Results are saved in `results/` directory:
```bash
ls -la results/
# report_bb84_qkd_20260219_143022.html
# report_bb84_qkd_20260219_143022.json
```

Open the HTML report in your browser to see detailed results.

## What's Next?

### Run All Benchmarks

```bash
# Run complete benchmark suite
make benchmark
```

This tests:
1. **BB84 QKD** - Quantum key distribution protocol
2. **Q-SVM IDS** - Quantum SVM for intrusion detection  
3. **Q-BFT** - Quantum Byzantine fault tolerance

### Try Your Own Quantum Program

1. **Create your program** (`my_program.py`):
```python
from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister

qr = QuantumRegister(2, 'q')
cr = ClassicalRegister(2, 'c')
circuit = QuantumCircuit(qr, cr)

# Your quantum algorithm here
circuit.h(qr[0])
circuit.cx(qr[0], qr[1])
circuit.measure(qr, cr)
```

2. **Create specification** (`my_spec.json`):
```json
{
  "properties": [
    {
      "name": "entanglement",
      "type": "correctness",
      "description": "Qubits should be entangled"
    }
  ],
  "statistical_tests": [
    {
      "name": "bell_state_distribution",
      "type": "chi_square",
      "expected_distribution": {
        "00": 0.5,
        "11": 0.5
      }
    }
  ]
}
```

3. **Run verification**:
```bash
docker-compose run qusecverify python quSecverify.py verify \
    my_program.py \
    --spec my_spec.json \
    --modules smt mutation statistical
```

## Common Commands

### Using Make (Recommended)

```bash
make help          # Show all commands
make build         # Build containers
make test          # Run unit tests
make benchmark     # Run benchmarks
make verify        # Run example verification
make clean         # Clean up
make shell         # Open interactive shell
```

### Using Docker Compose Directly

```bash
# Run verification
docker-compose run qusecverify python quSecverify.py verify <program>

# Run benchmarks
docker-compose run qusecverify python quSecverify.py benchmark all

# Get framework info
docker-compose run qusecverify python quSecverify.py info

# Open shell for debugging
docker-compose run qusecverify /bin/bash
```

### Using Python Directly (Local Install)

```bash
# Install dependencies
pip install -r requirements.txt

# Run verification
python quSecverify.py verify <program>
```

## Understanding the Output

### Verification Report Structure

```
QuSecVerify Report
├── Executive Summary
│   ├── Overall Status (PASS/WARNING/FAIL)
│   ├── Modules Run
│   └── Issues Found
│
├── SMT Verification
│   ├── Properties Verified
│   ├── Counterexamples
│   └── Verification Time
│
├── Mutation Testing
│   ├── Mutation Score
│   ├── Mutants Killed/Survived
│   └── Operator Breakdown
│
└── Statistical Testing
    ├── Tests Passed/Failed
    ├── Chi-Square Results
    └── Ancilla Assertions
```

### Reading Results

**SMT Verification:**
- ✅ **Verified**: Property holds mathematically
- ❌ **Violated**: Counterexample found
- ⚠️ **Unknown**: Timeout or undecidable

**Mutation Testing:**
- **Mutation Score**: % of mutants killed
- **Good**: > 80%
- **Acceptable**: 60-80%
- **Poor**: < 60%

**Statistical Testing:**
- **P-value < α**: Distribution differs (test fails)
- **P-value ≥ α**: Distribution matches (test passes)

## Troubleshooting

### Issue: Docker build fails

**Solution:**
```bash
# Clean everything and rebuild
docker-compose down -v
docker system prune -a
docker-compose build --no-cache
```

### Issue: Out of memory

**Solution:** Reduce test parameters in `config/qusecverify.yaml`:
```yaml
statistical:
  shots: 1000  # Instead of 10000
smt:
  max_qubits: 20  # Instead of 30
```

### Issue: Module import errors

**Solution:**
```bash
# Ensure you're in the project directory
cd /path/to/qusecverify

# Rebuild container
docker-compose build
```

### Issue: Permission denied

**Solution:**
```bash
# Fix file permissions
chmod +x quickstart.sh
chmod -R 755 results logs
```

## Configuration

### Custom Configuration File

Create `my_config.yaml`:
```yaml
log_level: DEBUG
output_dir: my_results

smt:
  timeout: 600
  max_qubits: 50

mutation:
  max_mutants_per_operator: 20

statistical:
  shots: 50000
```

Use with:
```bash
python quSecverify.py verify program.py --config my_config.yaml
```

## Examples

### Example 1: Verify Bell State

```bash
docker-compose run qusecverify python quSecverify.py verify \
    examples/simple_entanglement.py \
    --modules statistical
```

### Example 2: Mutation Testing Only

```bash
docker-compose run qusecverify python quSecverify.py verify \
    benchmarks/bb84_qkd.py \
    --modules mutation
```

### Example 3: Custom Output Directory

```bash
docker-compose run qusecverify python quSecverify.py verify \
    benchmarks/qsvm_ids.py \
    --output results/qsvm_test_$(date +%Y%m%d)
```

## Learning Resources

1. **README.md** - Complete framework documentation
2. **USAGE.md** - Detailed usage guide
3. **IMPLEMENTATION.md** - Technical implementation details
4. **examples/** - Sample programs and specifications
5. **benchmarks/** - Case study implementations

## Getting Help

- **Documentation**: See README.md and USAGE.md
- **Examples**: Check examples/ directory
- **Tests**: Run `make test` to see if everything works
- **Logs**: Check logs/ directory for debugging
- **Issues**: Open a GitHub issue

## Performance Tips

1. Start with small circuits (< 10 qubits)
2. Run modules individually first
3. Use `--modules smt` for quick checks
4. Increase timeout for complex circuits
5. Enable parallel execution in config

## Next Steps

Now that you're up and running:

1. ✅ Run the benchmark suite
2. ✅ Read the case study implementations
3. ✅ Create your own quantum program
4. ✅ Write specifications for your use case
5. ✅ Integrate into your development workflow

## Success Checklist

- [ ] Docker environment working
- [ ] BB84 benchmark runs successfully
- [ ] Generated verification report
- [ ] Understood report structure
- [ ] Created custom program
- [ ] Written specification
- [ ] Run full verification

**Congratulations!** You're ready to use QuSecVerify for quantum security verification.

---

For more information:
- **Full Documentation**: README.md
- **Usage Guide**: USAGE.md
- **Implementation Details**: IMPLEMENTATION.md
