#!/bin/bash

# QuSecVerify Quick Start Script

echo "=================================================="
echo "QuSecVerify - Quick Start"
echo "=================================================="
echo ""

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed. Please install Docker Compose first."
    exit 1
fi

echo "✓ Docker and Docker Compose are installed"
echo ""

# Build containers
echo "Building Docker containers..."
docker-compose build

if [ $? -eq 0 ]; then
    echo "✓ Build successful"
else
    echo "❌ Build failed"
    exit 1
fi

echo ""
echo "=================================================="
echo "Running Example Verifications"
echo "=================================================="
echo ""

# Run BB84 benchmark
echo "1. Running BB84 QKD Benchmark..."
docker-compose run --rm qusecverify python benchmarks/bb84_qkd.py
echo ""

# Run QSVM benchmark
echo "2. Running Quantum SVM IDS Benchmark..."
docker-compose run --rm qusecverify python benchmarks/qsvm_ids.py
echo ""

# Run QBFT benchmark
echo "3. Running Quantum BFT Benchmark..."
docker-compose run --rm qusecverify python benchmarks/qbft_consensus.py
echo ""

echo "=================================================="
echo "Quick Start Complete!"
echo "=================================================="
echo ""
echo "Next steps:"
echo "  1. View results in ./results/ directory"
echo "  2. Try running: docker-compose run qusecverify python quSecverify.py info"
echo "  3. Read the README.md for more examples"
echo ""
echo "For full verification, run:"
echo "  docker-compose run qusecverify python quSecverify.py benchmark all"
echo ""
