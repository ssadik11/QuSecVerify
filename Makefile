.PHONY: help build up down clean test benchmark verify logs shell

help:
	@echo "QuSecVerify - Makefile Commands"
	@echo "================================"
	@echo "build      - Build Docker containers"
	@echo "up         - Start all services"
	@echo "down       - Stop all services"
	@echo "test       - Run unit tests"
	@echo "benchmark  - Run all benchmarks"
	@echo "verify     - Run example verification"
	@echo "logs       - Show container logs"
	@echo "shell      - Open interactive shell in container"
	@echo "clean      - Clean up generated files and containers"

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

test:
	docker-compose run --rm qusecverify pytest tests/ -v

benchmark:
	docker-compose run --rm qusecverify python quSecverify.py benchmark all

verify:
	docker-compose run --rm qusecverify python quSecverify.py verify \
		benchmarks/bb84_qkd.py --modules smt mutation statistical

logs:
	docker-compose logs -f

shell:
	docker-compose run --rm qusecverify /bin/bash

clean:
	docker-compose down -v
	rm -rf results/* logs/* temp/* __pycache__
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

install:
	pip install -r requirements.txt

quickstart:
	./quickstart.sh
