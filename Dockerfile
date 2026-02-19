# QuSecVerify - Quantum Security Verification Framework
FROM python:3.10-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    git \
    libgmp-dev \
    libmpfr-dev \
    wget \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/results /app/logs /app/benchmarks

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV QUSECVERIFY_HOME=/app

# Expose port for potential web interface
EXPOSE 8080

# Default command
CMD ["python", "quSecverify.py", "--help"]
